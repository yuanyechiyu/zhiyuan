from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Chunk(Base):

    """
    Chunk类表示一个知识块，继承自Base类，用于在数据库中存储和管理文本块。

    这个类定义了一个名为"chunks"的表，包含多个字段，用于存储文本块的相关信息。
    """
    __tablename__ = "chunks"  # 指定数据库表名为"chunks"



    # 定义各个字段及其属性
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)  # 主键，自增长
    document_id: Mapped[int] = mapped_column(index=True)  # 文档ID，建立索引
    chunk_index: Mapped[int] = mapped_column(Integer)  # 块索引
    content: Mapped[str] = mapped_column(Text)  # 块内容，使用Text类型存储长文本