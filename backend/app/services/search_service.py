from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import KnowledgeBase
from app.rag.retrieval import search_fast, search_balanced, search_extreme

def _ensure_owned(db: Session, user_id: int, kb_id: int) -> None:
    kb = db.get(KnowledgeBase, kb_id)
    if kb is None or kb.user_id != user_id:
        raise HTTPException(status_code=404, detail="知识库不存在")

def search_documents(
    db: Session,
    user_id: int,
    question: str,
    scope: str,
    knowledge_base_ids: list[int],
    mode: str,
):
    """按 scope/mode 编排检索。scope=none 时不做检索，返回空列表。"""
    if scope == "none":
        return []

    kb_filter: dict = {"user_id": user_id}

    if scope == "single":
        if not knowledge_base_ids:
            raise HTTPException(status_code=400, detail="single 模式需指定知识库")
        kb_id = knowledge_base_ids[0]
        _ensure_owned(db, user_id, kb_id)
        kb_filter["knowledge_base_id"] = kb_id
    elif scope == "multiple":
        if not knowledge_base_ids:
            raise HTTPException(status_code=400, detail="multiple 模式需指定知识库")
        for kb_id in knowledge_base_ids:
            _ensure_owned(db, user_id, kb_id)
        kb_filter["knowledge_base_id"] = {"$in": knowledge_base_ids}
    # scope == "all"：仅 user_id 隔离

    if mode == "fast":
        return search_fast(question, k=4, filter=kb_filter)
    if mode == "balanced":
        return search_balanced(question, k=4, filter=kb_filter)
    if mode == "extreme":
        return search_extreme(question, k=4, filter=kb_filter)
    raise HTTPException(status_code=400, detail="不支持的 mode")