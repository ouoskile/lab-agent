from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.response import Response
from app.database import get_db
from app.dependencies.auth import get_current_user, get_current_admin
from app.models.user import User
from app.schemas.user import PasswordUpdateRequest, UserCreateRequest
from app.schemas.user import UserUpdateRequest
from app.services import user_service
from app.services.user_service import get_user_info as user_get_info
from app.services.user_service import update_user_info
from app.utils.jwt import create_access_token

router = APIRouter(prefix="/user",tags=["用户信息接口"])

@router.get("/me")
async def get_user_info(current_user:User=Depends(get_current_user)):
    """获取当前登录用户信息"""
    return Response.success(data=user_get_info(current_user))
@router.put("/me")
async def update_user_info(data: UserUpdateRequest,
                           current_user:User=Depends(get_current_user),
                           db: AsyncSession = Depends(get_db)):
    """更新当前用户信息"""
    res=await user_service.update_user_info(db,current_user,data)
    return Response.success(data=res)

@router.put("/password")
async def update_password(data: PasswordUpdateRequest,
                           current_user:User=Depends(get_current_user),
                           db: AsyncSession = Depends(get_db)):
    """更新当前用户信息"""
    await user_service.update_password(db,current_user,data)
    return Response.success()

@router.get("/list")
async def get_user_list(page : int=1, page_size:int=10, keywords:str |None=None, current_user:User=Depends(get_current_admin),db: AsyncSession = Depends(get_db)):
   res= await user_service.get_user_page_list(db,page,page_size,keywords)
   return Response.success(data=res)

@router.post("")
async def create_user(data: UserCreateRequest,current_user:User=Depends(get_current_admin) ,db: AsyncSession = Depends(get_db)):
    res = await user_service.create_user(db,data)
    return Response.success(data=res)

@router.put("/{user_id}")
async def update_user(user_id:int, data: UserUpdateRequest ,current_user:User=Depends(get_current_admin) ,db: AsyncSession = Depends(get_db)):
    res = await user_service.update_user(db,user_id,data)
    return Response.success(data=res)

@router.delete("/{user_id}")
async def delete_user(user_id:int, current_user:User=Depends(get_current_admin) ,db: AsyncSession = Depends(get_db)):
    await user_service.delete_user(db,user_id,current_user)
    return Response.success(
    )