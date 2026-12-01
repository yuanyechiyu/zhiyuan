import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Message(Base):

    """
    消息模型类，用于存储对话中的消息记录

    继承自Base类，使用SQLAlchemy ORM进行数据库映射
    """
    __tablename__ = "messages"  # 指定数据库表名为"messages"

    # 主键ID，自增长整数类型
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # 对话ID，使用UUID类型，并创建索引
    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    # 用户ID，整数类型，并创建索引
    user_id: Mapped[int] = mapped_column(index=True)
    # 消息角色，字符串类型，最大长度16
    role: Mapped[str] = mapped_column(String(16))
    # 消息内容，文本类型
    content: Mapped[str] = mapped_column(Text)
    # 消息来源，JSONB类型，可为空
    sources: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    # 消息模式，字符串类型，最大长度16，可为空
    mode: Mapped[str | None] = mapped_column(String(16), nullable=True)
    # 创建时间，日期时间类型，默认值为当前时间
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())