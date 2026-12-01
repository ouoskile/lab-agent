from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.exception import BusinessException
from app.common.response import PageResponse
from app.schemas.lab import (
    LabCreateRequest,
    LabUpdateRequest,
    LabResponse
)
from app.models.lab import Lab
from app.models.equipment import Equipment
from app.models.reservation import Reservation


async def get_lab_page_list(db: AsyncSession, page: int, page_size: int, keywords: str | None = None ,status:int | None = None):
    # 基础查询
    #select * from lab where name like '%计算机%';
    stmt = select(Lab)
    if keywords:
        stmt = stmt.where(Lab.name.ilike(f"%{keywords}%"))
    if status is not None:
        stmt = stmt.where(Lab.status == status)
    # 统计总数（条件必须和列表一致）
    count_stmt = select(func.count()).select_from(Lab)
    if keywords:
        count_stmt = count_stmt.where(Lab.name.ilike(f"%{keywords}%"))
    if status is not None:
        count_stmt = count_stmt.where(Lab.status == status)
    total_res = await db.execute(count_stmt)
    total = total_res.scalar_one()

    # 分页数据
    stmt = stmt.order_by(Lab.id.asc()).offset((page - 1) * page_size).limit(page_size)
    res = await db.execute(stmt)
    items = res.scalars().all()

    return PageResponse(
        list=[LabResponse.model_validate(item) for item in items],
        total=total
    )


async def create_lab(db: AsyncSession,data:LabCreateRequest):
    """新增"""
    stmt  = select(Lab).where(Lab.name == data.name)
    exist = await db.scalar(stmt)
    if exist:
        raise BusinessException(message="实验室已存在")
    lab= Lab(**data.model_dump()) #   {"key1":"value1","key2":"value2"} ->key1=value1,key2=value2
    db.add(lab)
    try:
        await db.flush()
        await db.refresh(lab)
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise BusinessException("新增失败，主键冲突")
    return LabResponse.model_validate(lab)

async def update_lab(db: AsyncSession, lab_id: int, data: LabUpdateRequest):
    """更新"""
    stmt = select(Lab).where(Lab.id == lab_id)
    lab = await db.scalar(stmt)
    if not lab:
        raise BusinessException(message="实验室不存在")
    payload = data.model_dump(exclude_none=True)
    new_name = payload.get("name")
    if new_name and new_name != lab.name:
        exist = await db.scalar(select(Lab).where(Lab.name == new_name, Lab.id != lab_id))
        if exist:
            raise BusinessException(message="实验室名称已存在")
    for field, value in payload.items():
        setattr(lab, field, value)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise BusinessException(message="更新失败，数据冲突")
    await db.refresh(lab)
    return LabResponse.model_validate(lab)

async def get_lab(db: AsyncSession, lab_id: int):
    stmt=select(Lab).where(Lab.id == lab_id)
    lab = await db.scalar(stmt)
    if not lab:
        raise BusinessException(message="实验室不存在")
    return LabResponse.model_validate(lab)
async def delete_lab(db: AsyncSession, lab_id: int):
    """删除"""
    stmt = select(Lab).where(Lab.id == lab_id)
    lab = await db.scalar(stmt)
    if not lab:
        raise BusinessException(message='实验室不存在')
    equipment_count = await db.scalar(
        select(func.count()).select_from(Equipment).where(Equipment.lab_id == lab_id)
    )
    if equipment_count:
        raise BusinessException(message="该实验室下还有设备，请先删除设备")
    reservation_count = await db.scalar(
        select(func.count()).select_from(Reservation).where(Reservation.lab_id == lab_id)
    )
    if reservation_count:
        raise BusinessException(message="该实验室还有预约记录，不能删除")
    await db.delete(lab)
    await db.commit()
    return True