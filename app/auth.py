"""API Key 鉴权依赖。"""

from fastapi import Header, HTTPException, status
from  . import config


def verify_api_key(x_api_key: str=Header(None,description="服务访问密钥") ):
    """校验请求头中的 X-API-Key，不对就返回 401。"""
    if x_api_key!=config.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key 缺失或无效，请检查请求头 X-API-Key")



