import jwt
from datetime import datetime,timedelta
from app.config import settings


def create_access_token(user_id:int):
    """创建jwt token"""
    expire=datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    payload = {
        "user_id":user_id,
        "exp":expire,
    }#exp是固定的key不能写成别的
    return jwt.encode(payload,settings.JWT_SECRET_KEY,algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token:str)->dict|None:
    """解析jwt token，非法或过期返回 None"""
    try:
        return jwt.decode(token,settings.JWT_SECRET_KEY,algorithms =[settings.JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None
