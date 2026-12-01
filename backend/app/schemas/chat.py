import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Scope = Literal["none", "single", "multiple", "all"]
Mode = Literal["fast", "balanced", "extreme"]

class ChatRequest(BaseModel):
    conversation_id: uuid.UUID | None = None
    question: str = Field(..., min_length=1)
    scope: Scope = "all"
    knowledge_base_ids: list[int] = []
    mode: Mode = "balanced"

class SourceItem(BaseModel):
    knowledge_base_id: int
    knowledge_base_name: str
    document_id: int
    document_name: str
    chunk_index: int
    content: str

class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    conversation_id: uuid.UUID
    role: str
    content: str
    sources: list | None = None
    mode: str | None = None
    created_at: datetime

class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str | None = None
    title_status: str
    created_at: datetime
    updated_at: datetime