from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.response import Response
from app.database import get_db
from app.dependencies.auth import get_current_admin,get_current_user
from app.models.lab import Lab
from app.models.user import User
from app.schemas.lab import LabCreateRequest, LabUpdateRequest

from app.services import lab_service


router = APIRouter(prefix="/lab",tags=["实验室信息接口"])

@router.get("/list")
async def get_lab_list(page : int=1, page_size:int=10,status:int |None=None, keywords:str |None=None, current_user:Lab=Depends(get_current_user),db: AsyncSession = Depends(get_db)):
   res= await lab_service.get_lab_page_list(db,page,page_size,keywords,status)
   return Response.success(data=res)


@router.get("/{lab_id}")
async def get_lab_list_student(lab_id:int,  current_user:Lab=Depends(get_current_user),db: AsyncSession = Depends(get_db)):
   res= await lab_service.get_lab(db,lab_id)
   return Response.success(data=res)

@router.post("")
async def create_lab(data: LabCreateRequest,current_user:Lab=Depends(get_current_admin) ,db: AsyncSession = Depends(get_db)):
    res = await lab_service.create_lab(db,data)
    return Response.success(data=res)

@router.put("/{lab_id}")
async def update_lab(lab_id:int, data: LabUpdateRequest ,current_user:Lab=Depends(get_current_admin) ,db: AsyncSession = Depends(get_db)):
    res = await lab_service.update_lab(db,lab_id,data)
    return Response.success(data=res)

@router.delete("/{lab_id}")
async def delete_lab(lab_id:int, current_user: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    await lab_service.delete_lab(db,lab_id)
    return Response.success(

    )