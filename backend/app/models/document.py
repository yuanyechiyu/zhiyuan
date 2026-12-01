from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Document(Base):

    """
    文档模型类，用于存储文档相关信息。
    继承自Base类，使用SQLAlchemy ORM定义数据库表结构。
    """
    __tablename__ = "documents"  # 指定数据库表名为"documents"

    # 定义文档ID字段，为主键，自增长
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # 定义用户ID字段，创建索引以提高查询性能
    user_id: Mapped[int] = mapped_column(index=True)
    # 定义知识库ID字段，创建索引以提高查询性能
    knowledge_base_id: Mapped[int] = mapped_column(index=True)
    # 定义文档名称字段，最大长度为255字符
    name: Mapped[str] = mapped_column(String(255))
    # 定义MinIO存储键字段，最大长度为512字符
    minio_key: Mapped[str] = mapped_column(String(512))
    # 定义文件大小字段，使用BigInteger类型，默认值为0
    file_size: Mapped[int] = mapped_column(BigInteger, default=0)
    # 定义文件类型字段，最大长度为32字符，默认值为"uploaded"
    file_type: Mapped[str] = mapped_column(String(32))
    # 定义文档状态字段，最大长度为32字符，默认值为"uploaded"
    status: Mapped[str] = mapped_column(String(32), default="uploaded")
    # 定义文档分块数量字段，默认值为0
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    # 定义向量ID列表字段，使用JSONB类型，可为空
    vector_ids: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    # 定义创建时间字段，默认值为当前时间
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())