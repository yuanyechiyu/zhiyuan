from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)

# 这是一个基础模型类，使用了SQLAlchemy的DeclarativeBase作为基类
# 通过继承DeclarativeBase，我们可以创建ORM模型
class Base(DeclarativeBase):
    pass  # 这里使用pass关键字表示类体为空，继承DeclarativeBase的所有功能

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()