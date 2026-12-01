import app.models  # noqa: F401  确保所有模型注册到 Base.metadata
from app.db.session import Base, engine

def create_tables() -> None:
    Base.metadata.create_all(bind=engine)