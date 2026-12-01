from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class KnowledgeBase(Base):

    """
    知识库模型类，用于存储和管理知识库的基本信息。
    继承自Base类，使用SQLAlchemy ORM进行数据库映射。

    属性:
        id: 知识库的唯一标识符，主键，自增
        user_id: 创建知识库的用户ID，建立索引
        name: 知识库名称，最大长度128字符
        description: 知识库描述，可选字段，使用Text类型
        created_at: 知识库创建时间，默认值为当前时间
        updated_at: 知识库更新时间，默认值为当前时间，并在更新时自动更新
    """
    __tablename__ = "knowledge_bases"  # 指定数据库表名为"knowledge_bases"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)  # 定义id字段为整数类型，主键，自增
    user_id: Mapped[int] = mapped_column(index=True)  # 定义user_id字段为整数类型，建立索引
    name: Mapped[str] = mapped_column(String(128))  # 定义name字段为字符串类型，最大长度128
    description: Mapped[str | None] = mapped_column(Text, nullable=True)  # 定义description字段为可空文本类型
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())  # 定义created_at字段为日期时间类型，默认值为当前时间
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )  # 定义updated_at字段为日期时间类型，默认值为当前时间，并在更新时自动更新