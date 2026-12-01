import uuid

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Conversation, Document, KnowledgeBase, Message
from app.services.search_service import search_documents

def _build_query(question: str, history: list[Message]) -> str:
    """把当前问题与最近历史拼接成一条独立 query 再检索。"""
    if not history:
        return question
    lines = []
    for m in history:
        role = "用户" if m.role == "user" else "助手"
        lines.append(f"{role}：{m.content}")
    return "\n".join(lines) + f"\n用户：{question}"

def get_or_create_conversation(
    db: Session, user_id: int, conversation_id: uuid.UUID | None
) -> Conversation:
    if conversation_id is not None:
        conv = db.get(Conversation, conversation_id)
        if conv is None or conv.user_id != user_id:
            raise HTTPException(status_code=404, detail="会话不存在")
        return conv
    conv = Conversation(user_id=user_id, title=None, title_status="pending")
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv

def get_recent_history(
    db: Session, conversation_id: uuid.UUID, limit: int
) -> list[Message]:
    rows = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.desc())
        .limit(limit)
        .all()
    )
    return rows[::-1]

def build_sources(db: Session, docs) -> list[dict]:
    """构建引用来源，文档名/知识库名以数据库当前记录为准，避免改名后仍显示旧名称。"""
    doc_ids = {
        doc.metadata.get("document_id")
        for doc, _score in docs
        if doc.metadata.get("document_id") is not None
    }
    kb_ids = {
        doc.metadata.get("knowledge_base_id")
        for doc, _score in docs
        if doc.metadata.get("knowledge_base_id") is not None
    }

    doc_names: dict[int, str] = {}
    if doc_ids:
        rows = (
            db.query(Document.id, Document.name)
            .filter(Document.id.in_(doc_ids))
            .all()
        )
        doc_names = {doc_id: name for doc_id, name in rows}

    kb_names: dict[int, str] = {}
    if kb_ids:
        kb_names = {
            kb.id: kb.name
            for kb in db.query(KnowledgeBase).filter(KnowledgeBase.id.in_(kb_ids)).all()
        }

    result = []
    for doc, _score in docs:
        document_id = doc.metadata.get("document_id")
        kb_id = doc.metadata.get("knowledge_base_id")
        result.append(
            {
                "knowledge_base_id": kb_id,
                "knowledge_base_name": kb_names.get(kb_id)
                or doc.metadata.get("knowledge_base_name"),
                "document_id": document_id,
                "document_name": doc_names.get(document_id)
                or doc.metadata.get("document_name"),
                "chunk_index": doc.metadata.get("chunk_index"),
                "content": doc.page_content,
            }
        )
    return result

def prepare(
    db: Session,
    user_id: int,
    question: str,
    scope: str,
    knowledge_base_ids: list[int],
    mode: str,
    conversation_id: uuid.UUID | None,
):
    """准备阶段：建/取会话、取历史拼 query、存用户消息、检索。"""
    conv = get_or_create_conversation(db, user_id, conversation_id)

    # 先取历史（不含当前这条），避免当前问题重复出现
    history = get_recent_history(db, conv.id, settings.short_memory_window)
    query = _build_query(question, history)

    db.add(
        Message(
            conversation_id=conv.id, user_id=user_id, role="user", content=question
        )
    )
    db.commit()

    docs = search_documents(db, user_id, query, scope, knowledge_base_ids, mode)
    return conv, docs

def save_assistant_message(
    db: Session,
    conversation_id: uuid.UUID,
    user_id: int,
    content: str,
    sources: list[dict],
    mode: str,
) -> Message:
    msg = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role="assistant",
        content=content,
        sources=sources or None,
        mode=mode,
    )
    db.add(msg)
    # 触发会话的 onupdate，使最近活跃的会话排在历史列表前面
    conv = db.get(Conversation, conversation_id)
    if conv is not None:
        conv.updated_at = func.now()
    db.commit()
    db.refresh(msg)
    return msg

def set_title(db: Session, conv: Conversation, title: str) -> None:
    conv.title = title
    conv.title_status = "done"
    db.commit()