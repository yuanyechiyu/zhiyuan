from datetime import datetime, timezone, timedelta

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings

# 创建一个密码上下文对象，用于处理密码哈希和验证
# 使用bcrypt哈希算法，并自动弃用旧的哈希方法
pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

def hash_password(password: str) -> str:

    """
    使用pwd_context对密码进行哈希加密

    参数:
        password (str): 需要加密的原始密码字符串

    返回:
        str: 加密后的密码字符串
    """
    return pwd_context.hash(password)  # 调用pwd_context的hash方法进行密码哈希

def verify_password(plain_password: str,password_hash: str) -> bool:

    """
    验证密码是否匹配哈希值

    参数:
        plain_password (str): 用户输入的明文密码
        password_hash (str): 数据库中存储的密码哈希值

    返回:
        bool: 如果密码匹配返回True，否则返回False
    """
    return pwd_context.verify(plain_password,password_hash)  # 使用pwd_context的verify方法验证密码

def create_access_token(user_id: int) -> str:
    """
    创建访问令牌的函数
    参数:
        user_id (int): 用户ID
    返回:
        str: JWT格式的访问令牌
    该函数会生成一个JWT令牌，包含用户ID和过期时间信息
    """
    # 计算过期时间，使用当前UTC时间加上配置的过期分钟数
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    # 构建JWT载荷，包含用户ID(sub)和过期时间(exp)
    payload = {"sub": str(user_id), "exp": expire}
    # 使用密钥和HS256算法编码JWT令牌
    return jwt.encode(payload,settings.jwt_secret,algorithm="HS256")

def decode_token(token: str) -> int | None:
    """
    解码并验证JWT令牌的函数
    参数:
        token (str): JWT令牌字符串
    返回:
        int | None: 解码成功返回用户ID，解码失败返回None
    该函数会验证JWT令牌的有效性，并提取用户ID
    """
    try:
        # 使用密钥和HS256算法解码JWT令牌
        payload = jwt.decode(token,settings.jwt_secret,algorithms=["HS256"])
        # 从载荷中获取用户ID(sub)
        sub = payload.get("sub")
        # 如果用户ID存在，则转换为整数返回，否则返回None
        return int(sub) if sub is not None else None
    # 捕获JWT解码过程中可能出现的各种错误
    except (JWTError,ValueError,TypeError):
        return None