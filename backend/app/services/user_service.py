from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from operator import or_
from app.common.exception import BusinessException
from app.common.response import PageResponse
from app.schemas.user import PasswordUpdateRequest, UserCreateRequest
from app.schemas.user import UserResponse, UserUpdateRequest
from app.models.user import User
from app.utils.password import verify_password, hash_password


def get_user_info(user: User) -> UserResponse:
    return UserResponse.model_validate(user)


async def update_user_info(db: AsyncSession,user:User,data:UserUpdateRequest):
    user_dict=data.model_dump(exclude_none=True,exclude={"role","status"})     #pydatic对象转换成字典
    for field,value in user_dict.items():
        setattr(user,field,value)
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)

async def update_password(db: AsyncSession,user:User,data:PasswordUpdateRequest):
     if not verify_password(data.old_password,user.password):
         raise BusinessException(message="原密码错误")
     if data.old_password == data.new_password:
         raise BusinessException(message="新密码不能跟原密码相同")
     if len(data.new_password) < 6:
         raise BusinessException(message="新密码长度不能少于6位")
     user.password=hash_password(data.new_password)
     await db.commit()

async def get_user_page_list(db: AsyncSession, page: int, page_size: int, keywords: str | None = None):
    # 基础查询
    #select * from users where username like '%张%'，or name like '%张%';
    stmt = select(User)
    if keywords:
        stmt = stmt.where(or_(User.username.like(f"%{keywords}%"),
                              User.name.like(f"%{keywords}%"),
        ))

    # 统计总数（条件必须和列表一致）
    count_stmt = select(func.count()).select_from(User)
    if keywords:
        count_stmt = count_stmt.where(or_(User.username.like(f"%{keywords}%"),
                                          User.name.like(f"%{keywords}%")))
    total_res = await db.execute(count_stmt)
    total = total_res.scalar_one()

    # 分页数据
    stmt = stmt.order_by(User.id.asc()).offset((page - 1) * page_size).limit(page_size)
    res = await db.execute(stmt)
    items = res.scalars().all()

    return PageResponse(
        list=[UserResponse.model_validate(item) for item in items],
        total=total
    )


async def create_user(db: AsyncSession,data:UserCreateRequest):
    """新增用户"""
    stmt  = select(User).where(User.username == data.username)
    exist = await db.scalar(stmt)
    if exist:
        raise BusinessException(message="用户已存在")
    user= User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name,
        role=data.role,
        email=data.email,
        phone=data.phone,
        avatar=data.avatar,
        status=data.status,
    )
    db.add(user)
    try:
        await db.flush()
        await db.refresh(user)
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise BusinessException("新增失败，主键冲突")
    return UserResponse.model_validate(user)

async def update_user(db: AsyncSession, user_id: int, data: UserUpdateRequest):
    """更新用户"""
    stmt = select(User).where(User.id == user_id)
    user = await db.scalar(stmt)
    if not user:
        raise BusinessException(message="用户不存在")
    payload = data.model_dump(exclude_none=True)
    for field, value in payload.items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)

async def delete_user(db: AsyncSession, user_id: int,currut_user: User):
    """删除用户"""
    if user_id == currut_user.id:
        raise BusinessException(message="不能删除当前登录的账号")
    stmt = select(User).where(User.id == user_id)
    user = await db.scalar(stmt)
    if not user:
        raise BusinessException(message='用户不存在')
    await db.delete(user)
    await db.commit()
