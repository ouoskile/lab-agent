from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped,mapped_column
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import DateTime
from app.config import settings
from datetime import datetime
engine=create_async_engine(settings.DATABASE_URL)

#数据库session会话链接工厂
SessionLocal= sessionmaker (bind=engine,autoflush=False,class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with SessionLocal() as db:
        yield db


class Base(DeclarativeBase):
    id: Mapped[int]=mapped_column(primary_key=True,autoincrement=True,comment="主键ID",sort_order=1)
    create_time: Mapped[datetime]=mapped_column(DateTime,default=datetime.now,comment="创建时间")
    update_time: Mapped[datetime]=mapped_column(DateTime,default=datetime.now,onupdate=datetime.now, comment="更新时间")