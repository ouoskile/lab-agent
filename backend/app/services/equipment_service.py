from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.exception import BusinessException
from app.common.response import PageResponse
from app.models.lab import Lab
from app.schemas.equipment import (
    EquipmentCreateRequest,
    EquipmentResponse,
    EquipmentUpdateRequest
)
from app.models.equipment import Equipment
from app.models.reservation import Reservation


async def get_equipment_page_list(db: AsyncSession, page: int, page_size: int, keywords: str | None = None,lab_id:int |None = None):
    stmt = select(Equipment).options(selectinload(Equipment.lab)) # 预加载
    if lab_id:
        stmt = stmt.where(Equipment.lab_id==lab_id)
    if keywords:
        stmt = stmt.where(Equipment.name.ilike(f"%{keywords}%"))

    count_stmt = select(func.count()).select_from(Equipment)
    if lab_id:
        count_stmt = count_stmt.where(Equipment.lab_id == lab_id)
    if keywords:
        count_stmt = count_stmt.where(Equipment.name.ilike(f"%{keywords}%"))
    total_res = await db.execute(count_stmt)
    total = total_res.scalar_one()

    stmt = stmt.order_by(Equipment.id.asc()).offset((page - 1) * page_size).limit(page_size)
    res = await db.execute(stmt)
    items = res.scalars().all()
    result=[]
    for item in items:
        resp=EquipmentResponse.model_validate(item)
        resp.lab_name = item.lab.name if item.lab is not None else None
        result.append(resp)
    return PageResponse(list=result,total=total)



async def create_equipment(db: AsyncSession,data:EquipmentCreateRequest):
    """新增"""
    stmt  = select(Equipment).where(Equipment.name == data.name)
    exist = await db.scalar(stmt)
    if exist:
        raise BusinessException(message="实验室设备已存在")
    equipment= Equipment(**data.model_dump())
    db.add(equipment)
    try:
        await db.flush()
        await db.refresh(equipment)
        await db.commit()
        eq_stmt = select(Equipment).options(selectinload(Equipment.lab)).where(Equipment.id == equipment.id)
        eq_full = await db.scalar(eq_stmt)
        res = EquipmentResponse.model_validate(eq_full)
        res.lab_name = eq_full.lab.name if eq_full.lab is not None else None
    except IntegrityError:
        await db.rollback()
        raise BusinessException("新增失败，主键冲突")
    return res


async def update_equipment(db: AsyncSession, equipment_id: int, data: EquipmentUpdateRequest):
    """更新"""
    stmt = select(Equipment).where(Equipment.id == equipment_id)
    equipment = await db.scalar(stmt)
    if not equipment:
        raise BusinessException(message="实验室设备不存在")
    payload = data.model_dump(exclude_none=True)
    lab_id= payload.get("lab_id",equipment.lab_id)
    name= payload.get("name",equipment.name)
    lab_stmt = select(Lab).where(Lab.id ==lab_id)
    lab = await db.scalar(lab_stmt)
    if not lab:
        raise BusinessException(message="实验室不存在")
    exsit_stmt=select(Equipment).where(Equipment.lab_id==lab_id,Equipment.name==name,Equipment.id!=equipment_id)
    exsit=await db.scalar(exsit_stmt)
    if exsit:
        raise BusinessException(message="同一个实验室不能存在同名的设备")
    for field, value in payload.items():
        setattr(equipment, field, value)

    await db.commit()
    full_stmt = select(Equipment).options(selectinload(Equipment.lab)).where(Equipment.id == equipment_id)
    equipment_full = await db.scalar(full_stmt)
    resp = EquipmentResponse.model_validate(equipment_full)
    resp.lab_name = equipment_full.lab.name if equipment_full.lab is not None else None
    return resp

async def delete_equipment(db: AsyncSession, equipment_id: int):
    """删除"""
    stmt = select(Equipment).where(Equipment.id == equipment_id)
    equipment = await db.scalar(stmt)
    if not equipment:
        raise BusinessException(message='实验室设备不存在')
    reservation_count = await db.scalar(
        select(func.count()).select_from(Reservation).where(Reservation.equipment_id == equipment_id)
    )
    if reservation_count:
        raise BusinessException(message="该设备还有预约记录，不能删除")
    await db.delete(equipment)
    await db.commit()
    return True