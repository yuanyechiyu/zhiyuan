import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import SessionLocal, get_db
from app.models import Conversation, Message, User
from app.rag.generator import generate_title, stream_answer
from app.schemas.chat import ChatRequest, ConversationResponse, MessageResponse
from app.services import generation_service

router = APIRouter(prefix="/chat", tags=["问答"])

@router.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """返回当前用户的会话列表，按最近更新时间倒序。"""
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

def _get_owned_conversation(
    db: Session, user_id: int, conversation_id: uuid.UUID
) -> Conversation:
    conv = db.get(Conversation, conversation_id)
    if conv is None or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    return conv

@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
def list_messages(
    conversation_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """返回指定会话的全部消息，按时间正序。"""
    _get_owned_conversation(db, user.id, conversation_id)
    return (
        db.query(Message)
        .filter(
            Message.conversation_id == conversation_id,
            Message.user_id == user.id,
        )
        .order_by(Message.id.asc())
        .all()
    )

@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除会话及其消息记录。"""
    conv = _get_owned_conversation(db, user.id, conversation_id)
    db.query(Message).filter(
        Message.conversation_id == conversation_id,
        Message.user_id == user.id,
    ).delete()
    db.delete(conv)
    db.commit()
    return {"message": "已删除"}

def _sse(event: str, data: dict) -> dict:
    return {"event": event, "data": json.dumps(data, ensure_ascii=False)}

def _stream(db, user_id: int, payload: ChatRequest):
    conv, docs = generation_service.prepare(
        db,
        user_id,
        payload.question,
        payload.scope,
        payload.knowledge_base_ids,
        payload.mode,
        payload.conversation_id,
    )

    yield _sse(
        "meta",
        {"conversation_id": str(conv.id), "scope": payload.scope, "mode": payload.mode},
    )

    answer_parts = []
    retrieval = payload.scope != "none"
    try:
        got_any = False
        for chunk in stream_answer(
            payload.question, docs, k=4, retrieval=retrieval
        ):
            text = chunk.content if isinstance(chunk.content, str) else str(chunk.content)
            if text:
                got_any = True
                answer_parts.append(text)
                yield _sse("delta", {"content": text})
        if retrieval and not got_any:
            fallback = "根据现有资料无法回答。"
            answer_parts.append(fallback)
            yield _sse("delta", {"content": fallback})
    except Exception as e:
        yield _sse("error", {"message": str(e)})
        return

    answer = "".join(answer_parts)
    sources = generation_service.build_sources(db, docs)
    generation_service.save_assistant_message(
        db, conv.id, user_id, answer, sources, payload.mode
    )

    # 首答后用小模型重命名会话标题（剥离 think，已在 generator 里处理）
    if conv.title_status == "pending":
        try:
            title = generate_title(f"用户：{payload.question}\n助手：{answer[:200]}")
            generation_service.set_title(db, conv, title)
        except Exception:
            conv.title_status = "failed"
            db.commit()

    yield _sse("sources", {"sources": sources, "conversation_id": str(conv.id)})
    yield _sse("done", {"conversation_id": str(conv.id)})

@router.post("/stream")
def chat_stream(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
):
    def event_generator():
        db = SessionLocal()
        try:
            for event in _stream(db, user.id, payload):
                yield event
        finally:
            db.close()

    return EventSourceResponse(event_generator())