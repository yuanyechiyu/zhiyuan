from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class User(Base):

    """
    用户模型类，继承自Base基类，用于定义用户表的结构和字段。
    使用SQLAlchemy ORM进行数据库映射，包含用户的基本信息字段。
    """
    __tablename__ = "users"  # 指定数据库表名为"users"

    # 定义用户ID字段，为主键，自增
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # 定义用户名字段，最大长度64，唯一约束，可为空
    username: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    # 定义电话字段，最大长度20，唯一约束，可为空，并创建索引
    phone: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True, index=True)
    # 定义密码哈希字段，最大长度255，可为空
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # 创建时间字段，默认值为当前时间，由数据库服务器自动设置
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # 更新时间字段，默认值为当前时间，并在记录更新时自动更新
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )