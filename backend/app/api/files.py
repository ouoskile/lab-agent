import os.path
from pathlib import Path
from fastapi import APIRouter, File, UploadFile
import time
import uuid
from app.common.exception import BusinessException
from app.common.response import Response
from app.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE, UPLOAD_DIR
from app.schemas.files import FileResponse

router=APIRouter(prefix="/files",tags=["文件管理"])

@router.post("/upload")
def upload(file: UploadFile = File(...)):
    """文件上传接口"""
    if not  file.filename:
        raise BusinessException(message="文件名不能为空")
    #原始的文件名，用户头像
    original_name= os.path.basename(file.filename)
    #文件后缀检测
    ext= Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise BusinessException(message=f"不支持的文件后缀:{ext}")
    #文件大小检测
    if file.size and file.size > MAX_FILE_SIZE:
        raise BusinessException(message=f"文件大小不能超过:{MAX_FILE_SIZE//1024//1024}MB")
    #设置唯一文件名称   19991021_dadqdfwq.jpg
    disk_name=f"{int(time.time() * 1000)}{uuid.uuid4().hex[:8]}{ext}"
    save_path=UPLOAD_DIR/ disk_name

    #流式写文件，并累计大小，防止 file.size 为空时绕过限制
    total_size = 0
    try:
        with open(save_path,mode="wb") as f:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > MAX_FILE_SIZE:
                    raise BusinessException(message=f"文件大小不能超过:{MAX_FILE_SIZE//1024//1024}MB")
                f.write(chunk)
    except Exception:
        save_path.unlink(missing_ok=True)
        raise
    return Response.success(data=FileResponse(original_name=original_name,disk_name=disk_name,size=total_size,url=f"/uploads/{disk_name}"))
