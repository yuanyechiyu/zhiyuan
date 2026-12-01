from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Document, KnowledgeBase
from app.schemas.document import KnowledgeBaseCreate, KnowledgeBaseUpdate
from app.services.document_service import delete_document

def _get_owned(db: Session, user_id: int, kb_id: int) -> KnowledgeBase:
    kb = db.get(KnowledgeBase, kb_id)  # 从数据库获取知识库
    if kb is None or kb.user_id != user_id:  # 检查知识库是否存在且属于该用户
        raise HTTPException(status_code=404, detail="知识库不存在")  # 抛出404异常
    return kb  # 返回知识库对象

def create_knowledge_base(
    db: Session, user_id: int, payload: KnowledgeBaseCreate
) -> KnowledgeBase:
    # 创建KnowledgeBase实例，使用提供的用户ID和payload中的名称及描述
    kb = KnowledgeBase(
        user_id=user_id,
        name=payload.name,
        description=payload.description,
    )
    # 将新创建的知识库对象添加到数据库会话中
    db.add(kb)
    # 提交数据库会话中的所有更改，将知识库持久化到数据库
    db.commit()
    # 从数据库中刷新知识库对象，确保获取到最新的数据库状态
    db.refresh(kb)
    # 返回创建的知识库对象
    return kb

def list_knowledge_bases(db: Session, user_id: int) -> list[KnowledgeBase]:
    return (
        db.query(KnowledgeBase)  # 查询KnowledgeBase表
        .filter(KnowledgeBase.user_id == user_id)  # 筛选条件：用户ID匹配
        .order_by(KnowledgeBase.id.desc())  # 按ID降序排列
        .all()  # 获取所有符合条件的记录
    )

def get_knowledge_base(db: Session, user_id: int, kb_id: int) -> KnowledgeBase:
    return _get_owned(db, user_id, kb_id)  # 调用内部函数获取拥有权限的知识库

def update_knowledge_base(
    db: Session, user_id: int, kb_id: int, payload: KnowledgeBaseUpdate
) -> KnowledgeBase:
    # 获取用户拥有的知识库并进行验证
    kb = _get_owned(db, user_id, kb_id)
    # 如果payload中提供了name，则更新知识库名称
    if payload.name is not None:
        kb.name = payload.name
    # 如果payload中提供了description，则更新知识库描述
    if payload.description is not None:
        kb.description = payload.description
    # 提交数据库更改
    db.commit()
    # 刷新知识库对象以获取最新数据
    db.refresh(kb)
    # 返回更新后的知识库对象
    return kb

def delete_knowledge_base(db: Session, user_id: int, kb_id: int) -> None:
    # 获取用户拥有的知识库
    kb = _get_owned(db, user_id, kb_id)
    # 查询该知识库下属于该用户的所有文档
    docs = (
        db.query(Document)
        .filter(Document.knowledge_base_id == kb_id, Document.user_id == user_id)
        .all()
    )
    # 遍历并删除每个文档
    for doc in docs:
        delete_document(db, user_id, kb_id, doc.id)
    # 删除知识库记录
    db.delete(kb)
    # 提交数据库事务
    db.commit()