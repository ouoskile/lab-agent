import asyncio
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.exception import BusinessException
from app.common.response import PageResponse
from app.database import SessionLocal
from app.models.lab import Lab
from app.models.reservation import Reservation
from app.models.user import User
from app.models.equipment import Equipment
from app.schemas.reservation import ReservationCreateRequest, ReservationResponse

from sqlalchemy.orm import selectinload

async def get_reservation_page_list(
    db: AsyncSession,
    current_user: User,
    page: int,
    page_size: int,
    status: int | None = None,
):
    """查询预约的记录"""
    where_cond = []
    if current_user.role != "admin":
        where_cond.append(Reservation.user_id == current_user.id)
    if status is not None:
        where_cond.append(Reservation.status == status)

    # count 语句
    count_stmt = select(func.count(Reservation.id)).where(*where_cond)
    total = await db.scalar(count_stmt)

    # 分页列表 + 预加载
    stmt = (
        select(Reservation)
        .options(
            selectinload(Reservation.user),
            selectinload(Reservation.lab),
            selectinload(Reservation.equipment),
        )
        .where(*where_cond)
        .order_by(Reservation.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    res = await db.execute(stmt)
    items = res.scalars().all()

    result = []
    for item in items:
        res = ReservationResponse.model_validate(item)
        res.user_name = item.user.name if item.user else None
        res.lab_name = item.lab.name if item.lab else None
        res.equipment_name = item.equipment.name if item.equipment else None
        res.type = "设备" if item.equipment_id else "实验室"
        result.append(res)

    return PageResponse(list=result, total=total)

async def create_reservation(db: AsyncSession, current_user: User, data: ReservationCreateRequest):
    """创建预约记录"""
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")

    # 格式校验并统一成 HH:MM / YYYY-MM-DD，避免 "9:00" 这类字符串比较出错
    try:
        date_obj = datetime.strptime(data.date, "%Y-%m-%d")
        start_obj = datetime.strptime(data.start_time, "%H:%M")
        end_obj = datetime.strptime(data.end_time, "%H:%M")
    except ValueError:
        raise BusinessException(message="日期或时间格式错误，日期应为 YYYY-MM-DD，时间应为 HH:MM")
    data = data.model_copy(update={
        "date": date_obj.strftime("%Y-%m-%d"),
        "start_time": start_obj.strftime("%H:%M"),
        "end_time": end_obj.strftime("%H:%M"),
    })

    if data.date < current_date:
        raise BusinessException(message="预约的日期不能早于当前日期")
    if data.date == current_date and data.start_time < current_time:
        raise BusinessException(message="预约的开始时间不能早于当前时间")
    if data.date == current_date and data.end_time <= current_time:
        raise BusinessException(message="预约的结束时间必须晚于当前时间")

    if data.end_time <= data.start_time:
        raise BusinessException(message="预约的结束时间必须晚于开始时间")

    lab_stmt = select(Lab).where(Lab.id == data.lab_id)
    lab = await db.scalar(lab_stmt)
    if not lab:
        raise BusinessException(message="实验室不存在")
    if lab.status != 1:
        raise BusinessException(message="实验室已关闭")
    if lab.open_time and lab.open_time > data.start_time:
        raise BusinessException(message="预约时间不能早于实验室开放时间")
    if lab.close_time and lab.close_time < data.end_time:
        raise BusinessException(message="预约时间不能晚于实验室关闭时间")

    # equipment_id不为空 则表示预约的是实验室设备
    equipment: Equipment | None = None
    if data.equipment_id:
        equipment_stmt = select(Equipment).where(Equipment.id == data.equipment_id)
        equipment = await db.scalar(equipment_stmt)
        if data.equipment_id and not equipment:
            raise BusinessException(message="实验室设备不存在")
        if data.equipment_id and equipment and equipment.status != 1:
            raise BusinessException(message="实验室设备正在维修")

    # 时间段冲突校验
    reservation_stmt = select(Reservation).where(
        Reservation.lab_id == data.lab_id,
        Reservation.date == data.date,
        Reservation.status.in_([0, 1]),
        Reservation.start_time < data.end_time,
        Reservation.end_time > data.start_time,
    )
    if data.equipment_id:
        reservation_stmt = reservation_stmt.where(Reservation.equipment_id == data.equipment_id)
    else:
        reservation_stmt = reservation_stmt.where(Reservation.equipment_id.is_(None))

    reservation = await db.scalar(reservation_stmt)
    if reservation:
        raise BusinessException(message="该时间段已预约")

    # 新增预约
    reservation_model = Reservation(
        user_id=current_user.id,
        lab_id=data.lab_id,
        equipment_id=data.equipment_id,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
        remark=data.remark,
        status=0,
    )
    db.add(reservation_model)
    await db.commit()


async def cancel_reservation(db: AsyncSession, current_user: User,reservation_id: int):
    """学生取消预约"""
    stmt=select(Reservation).where(Reservation.id == reservation_id)
    items = await db.scalar(stmt)
    if not items:
        raise BusinessException(message="预约记录不存在")
    if items.user_id != current_user.id:
        raise BusinessException(message="无权限",code=403)
    if items.status != 0:
        raise BusinessException(message="当前状态无法取消")
    items.status = 3
    await db.commit()


async def audit_reservation(db: AsyncSession, reservation_id: int, status: int):
    """管理员审核预约"""
    if status not in [ 1, 2]:
        raise BusinessException(message="审核状态错误")
    stmt=select(Reservation).where(Reservation.id == reservation_id)
    items = await db.scalar(stmt)
    if not items:
        raise BusinessException(message="预约记录不存在")
    if items.status != 0:
        raise BusinessException(message="只有待审核的预约才能审核")
    items.status = status
    await db.commit()


async def expire_pending_reservations():
    """批量取消过期预约单"""
    db =SessionLocal()
    try:
        now=datetime.now()
        today=now.strftime("%Y-%m-%d")
        time=now.strftime("%H:%M")
        stmt=select(Reservation).where(Reservation.status == 0)
        res = await db.execute(stmt)
        items = res.scalars().all()
        changed=False
        for item in items:
            if item.date < today or (item.date == today and item.end_time <= time):
                item.status = 3
                changed=True
        if changed:
            await db.commit()
    finally:
        await db.close()

async def run_expire_scan():
    """1分钟扫描一次"""
    while True:
        await expire_pending_reservations()
        await asyncio.sleep(60)