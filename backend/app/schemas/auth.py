from pydantic import BaseModel, Field, ConfigDict, model_validator


# 定义短信发送请求模型
class SendSmsRequest(BaseModel):
    phone: str = Field(...,description="手机号")  # 手机号字段，必填，附带描述

# 定义短信登录请求模型
class SmsLoginRequest(BaseModel):
    phone: str  # 手机号字段
    code: str    # 验证码字段

# 定义用户注册请求模型
class RegisterRequest(BaseModel):
    username: str       # 用户名字段
    password: str       # 密码字段
    phone: str | None = None  # 手机号字段，可选

# 定义用户登录请求模型
class LoginRequest(BaseModel):
    account: str = Field(...,description="用户名或手机号")  # 账号字段，必填，可以是用户名或手机号
    password: str       # 密码字段

# 定义设置密码请求模型
class SetPasswordRequest(BaseModel):
    password: str  # 密码字段
    code: str      # 验证码字段

# 定义修改用户名请求模型
class UpdateProfileRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=64)

# 定义修改密码请求模型
class ChangePasswordRequest(BaseModel):
    old_password: str | None = None
    new_password: str = Field(..., min_length=6, max_length=128)

# 定义用户响应模型
class UserResponse(BaseModel):
    # 配置模型，允许从属性直接创建模型实例
    model_config = ConfigDict(from_attributes=True)
    id: int                    # 用户ID字段
    username: str | None = None  # 用户名字段，可选
    phone: str | None = None     # 手机号字段，可选
    has_password: bool = False   # 是否已设置密码

    @model_validator(mode="before")
    @classmethod
    def _fill_has_password(cls, data):
        # 从 ORM 对象提取是否已设置密码，避免把密码哈希暴露给前端
        if isinstance(data, dict):
            return data
        return {
            "id": data.id,
            "username": data.username,
            "phone": data.phone,
            "has_password": bool(data.password_hash),
        }

# 定义登录响应模型
class LoginResponse(BaseModel):
    access_token: str      # 访问令牌字段
    token_type: str = "bearer"  # 令牌类型字段，默认值为"bearer"
    user: UserResponse      # 用户信息字段，类型为UserResponse模型