from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.response import Response
from app.database import get_db
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service


from sqlalchemy import select
router = APIRouter(prefix="/auth",tags=["权限验证"])

@router.post("/login")

async def login(data: LoginRequest,db:AsyncSession=Depends(get_db)):
     """登录"""
     result = await auth_service.login(db,data)
     #返回信息
     return Response.success(
            message="登录成功",
          data=result,)

@router.post("/register")

async def register (data: RegisterRequest,db:AsyncSession=Depends(get_db)):
     """注册"""
     await auth_service.register(db,data)
     #返回信息
     return Response.success(
          message="注册成功")
