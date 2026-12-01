import asyncio
from fastapi import HTTPException
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.staticfiles import StaticFiles

from app.config import UPLOAD_DIR
from app.models.user import User
from app.models.lab import Lab
from app.models.equipment import Equipment
from app.models.reservation import Reservation
from app.database import Base, engine
from contextlib import asynccontextmanager
from app.common.exception import (BusinessException,
                                  business_exception_handler,
                                  http_exception_handler,
                                  validation_exception_handler,
                                  global_exception_handler)
from app.api import api
from starlette.middleware.cors import CORSMiddleware

from app.services import reservation_service
from app.services import kb_service  # 导入知识库服务


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 自动建表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 预约过期扫描后台任务
    scan_task = asyncio.create_task(reservation_service.run_expire_scan())

    # ========== 向量库预热 ==========
    print("[LIFESPAN] 服务启动，开始预热向量库...")
    try:
        col = kb_service.get_collection()
        print(f"[LIFESPAN] 向量库预热完成，向量总数：{col.count()}")
    except Exception as e:
        print(f"[LIFESPAN] 向量库预热失败：{e}，服务继续启动，RAG将在首次访问时重试")
    # =================================

    yield

    # 关闭阶段
    scan_task.cancel()
    try:
        await scan_task
    except asyncio.CancelledError:
        pass
    print("[LIFESPAN] 服务退出")


app = FastAPI(lifespan=lifespan)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api)

# 注册异常处理器
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 静态文件挂载
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.get("/")
def root():
    return {"message": "fastapi工程正在运行中"}
