import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Conversation(Base):

    """
    对话模型类，用于存储对话相关信息
    继承自Base类，使用SQLAlchemy ORM进行数据库映射
    """
    __tablename__ = "conversations"  # 指定数据库表名为"conversations"

    # 主键字段，使用UUID类型，默认值为新生成的UUID
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    # 用户ID字段，建立索引以提高查询效率
    user_id: Mapped[int] = mapped_column(index=True)
    # 对话标题字段，可选，最大长度为255字符
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # 标题状态字段，默认值为"pending"
    title_status: Mapped[str] = mapped_column(String(16), default="pending")
    # 创建时间字段，默认值为当前时间，由数据库服务器设置
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # 更新时间字段，默认值为当前时间，在记录更新时自动更新
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )