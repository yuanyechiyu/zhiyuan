from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User

# 导入 HTTPBearer 用于验证 Bearer Token
bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    # 使用 Depends 注入认证凭据，类型为 HTTPAuthorizationCredentials 或 None
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    # 使用 Depends 注入数据库会话
    db: Session = Depends(get_db),
) -> User:
    """从 Bearer Token 解析并返回当前登录用户。"""
    # 检查凭证是否存在，如果不存在则抛出未登录异常
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    # 解码token获取用户ID，如果解码失败则抛出登录失效异常
    user_id = decode_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已失效，请重新登录"
        )
    # 从数据库中查询用户，如果用户不存在则抛出用户不存在异常
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在"
        )
    # 返回查询到的用户对象
    return user