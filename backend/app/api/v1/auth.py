import secrets

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.infra.aliyun_sms import send_sms_code
from app.core.deps import get_current_user
from app.infra.redis_client import get_redis
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User
from app.schemas.auth import SendSmsRequest, SmsLoginRequest, LoginResponse, RegisterRequest, LoginRequest, \
    SetPasswordRequest, UserResponse, UpdateProfileRequest, ChangePasswordRequest

# 导入APIRouter，用于创建路由
router = APIRouter(prefix="/auth", tags=["认证"])

# 设置短信验证码的有效期为300秒（5分钟）
SMS_CODE_TTL = 300

# 根据手机号生成短信验证码的Redis键名
def _sms_code_key(phone: str) -> str:
    return f"sms:code:{phone}"

@router.post("/sms/send")
def send_sms(payload: SendSmsRequest):
    # 获取Redis连接
    r = get_redis()
    # 设置短信发送的冷却时间，60秒内不能重复发送
    # 使用set命令的nx参数确保键不存在时才设置，ex参数设置过期时间为60秒
    if not r.set(f"sms:cd:{payload.phone}", 1, ex=60, nx=True):
        # 如果设置失败，说明冷却时间内已发送过短信，抛出429状态码异常
        raise HTTPException(status_code=429, detail="发送过于频繁，请稍后再试")
    # 生成6位数字的短信验证码，不足6位前面补0
    code = f"{secrets.randbelow(1_000_000):06d}"
    # 调用发送短信验证码的函数，传入手机号和生成的验证码
    result = send_sms_code(payload.phone, code)
    # 检查短信发送结果，如果不成功则删除冷却键并抛出异常
    if result != "OK":
        r.delete(f"sms:cd:{payload.phone}")
        raise HTTPException(status_code=500, detail=f"短信发送失败: {result}")
    # 将验证码存储到Redis中，并设置过期时间（SMS_CODE_TTL常量定义的秒数）
    r.set(_sms_code_key(payload.phone), code, ex=SMS_CODE_TTL)

@router.post("/sms/login", response_model=LoginResponse)
def sms_login(payload: SmsLoginRequest, db: Session = Depends(get_db)):  # 定义短信登录函数，接收短信登录请求和数据库会话
    r = get_redis()  # 获取Redis连接
    fail_key = f"sms:fail:{payload.phone}"  # 设置失败次数的键名
    if int(r.get(fail_key) or 0) >= 5:  # 检查失败次数是否达到5次
        raise HTTPException(status_code=429, detail="尝试次数过多，请重新获取验证码")  # 抛出异常，提示用户尝试次数过多
    code = r.get(_sms_code_key(payload.phone))  # 从Redis获取存储的验证码
    if code is None or code != payload.code:  # 验证码为空或与输入不匹配
        r.incr(fail_key); r.expire(fail_key, 300)  # 增加失败次数并设置过期时间
        raise HTTPException(status_code=400, detail="验证码错误或已过期")  # 抛出异常，提示验证码错误或已过期
    r.delete(_sms_code_key(payload.phone)); r.delete(fail_key)  # 验证成功，删除验证码和失败计数

    user = db.query(User).filter(User.phone == payload.phone).first()  # 查询用户
    if user is None:  # 如果用户不存在
        user = User(phone=payload.phone)  # 创建新用户
        db.add(user)  # 添加到数据库
        db.commit()  # 提交事务
        db.refresh(user)  # 刷新用户数据

    token = create_access_token(user.id)  # 生成访问令牌
    return {"access_token": token, "user": user}  # 返回令牌和用户信息

@router.post("/register", response_model=LoginResponse)  # 定义注册路由，使用POST方法，返回登录响应模型
def register(payload: RegisterRequest, db: Session = Depends(get_db)):  # 注册函数，接收注册请求和数据库会话
    # 检查用户名是否已被注册
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="用户名已被注册")  # 如果用户名存在，抛出400错误
    # 检查手机号是否已被注册（如果提供了手机号）
    if payload.phone and db.query(User).filter(User.phone == payload.phone).first():
        raise HTTPException(status_code=400, detail="手机号已被注册")  # 如果手机号存在，抛出400错误

    # 创建新用户实例
    user = User(
        username=payload.username,
        phone=payload.phone,
        password_hash=hash_password(payload.password),  # 密码进行哈希处理
    )
    db.add(user)  # 将新用户添加到数据库
    db.commit()  # 提交数据库事务
    db.refresh(user)  # 刷新用户实例，获取最新数据

    # 创建访问令牌
    token = create_access_token(user.id)
    # 返回访问令牌和用户信息
    return {"access_token": token, "user": user}

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    # 根据用户名或手机号查询用户
    user = (
        db.query(User)
        .filter((User.username == payload.account) | (User.phone == payload.account))
        .first()
    )
    # 检查用户是否存在或密码是否为空
    if user is None or not user.password_hash:
        raise HTTPException(status_code=401, detail="账号或密码错误")
    # 验证密码是否正确
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="账号或密码错误")

    # 创建访问令牌
    token = create_access_token(user.id)
    # 返回访问令牌和用户信息
    return {"access_token": token, "user": user}

@router.patch("/profile", response_model=UserResponse)
def update_profile(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前用户的用户名。"""
    username = payload.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="用户名不能为空")
    exists = (
        db.query(User)
        .filter(User.username == username, User.id != user.id)
        .first()
    )
    if exists is not None:
        raise HTTPException(status_code=400, detail="用户名已被占用")
    user.username = username
    db.commit()
    db.refresh(user)
    return user

@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前用户的密码；已设置过密码时需要校验原密码。"""
    if user.password_hash and (
        not payload.old_password
        or not verify_password(payload.old_password, user.password_hash)
    ):
        raise HTTPException(status_code=400, detail="原密码错误")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"message": "密码修改成功"}

@router.post("/set-password")
def set_password(
    payload: SetPasswordRequest,  # 请求体，包含新密码和验证码
    user: User = Depends(get_current_user),  # 当前登录用户，通过依赖注入获取
    db: Session = Depends(get_db),  # 数据库会话，通过依赖注入获取
):
    r = get_redis()  # 获取Redis客户端实例
    fail_key = f"sms:fail:{user.phone}"  # 构建失败次数统计的Redis键
    # 检查失败次数是否超过限制，如果超过则抛出异常
    if int(r.get(fail_key) or 0) >= 5:
        raise HTTPException(
            status_code=429,  # HTTP状态码429表示请求过多
            detail="尝试次数过多，请重新获取验证码",
        )
    # 从Redis中获取存储的验证码
    code = r.get(_sms_code_key(user.phone))

    # 验证码验证逻辑：如果验证码不存在或不匹配
    if code is None or code != payload.code:
        # 增加失败次数并设置过期时间
        r.incr(fail_key); r.expire(fail_key, 300)
        raise HTTPException(
            status_code=400,  # HTTP状态码400表示请求错误
            detail="验证码错误或已过期",
        )
    # 验证成功后删除验证码和失败计数
    r.delete(_sms_code_key(user.phone)); r.delete(fail_key)
    # 更新用户密码哈希值
    user.password_hash = hash_password(payload.password)
    db.commit()  # 提交数据库事务
    return {"message": "密码设置成功"}  # 返回成功响应

# 获取当前用户信息的API端点
@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):  # 定义me函数，依赖get_current_user获取当前用户
    return user  # 返回当前用户信息
