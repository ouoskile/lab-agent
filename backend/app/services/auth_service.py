from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exception import BusinessException
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from app.schemas.user import UserResponse
from app.utils.jwt import create_access_token
from app.utils.password import verify_password,hash_password


async def login(db:AsyncSession, data:LoginRequest):
    # 根据用户账号查询数据库
    stmt = select(User).where(User.username == data.username)
    res = await db.execute(stmt)
    user = res.scalars().first()

    # 验证账号状态
    # 先判断用户是否存在
    if not user:
        raise BusinessException(message="账号或密码错误")
    # 再判断账号密码是否错误

    pwd_ok = verify_password(data.password, user.password)
    if not pwd_ok:
        raise BusinessException(message="账号或密码错误")

    if user.status != 1:
        raise BusinessException(message="账号已禁用")
    # 创建token
    token = create_access_token(user.id)
    return LoginResponse(token=token, user=UserResponse.model_validate(user))

async def register(db:AsyncSession, data:RegisterRequest):
    stmt = select(User).where(User.username == data.username)
    res = await db.execute(stmt)
    user = res.scalars().first()
    if user:
        raise BusinessException(message="账号已存在")
    user_model=User(username=data.username,
         password=hash_password(data.password),
         name=data.name or data.username,
         role="student",
         status=1,
         )
    db.add(user_model)
    await db.commit()
    await db.refresh(user_model)
    return user_model