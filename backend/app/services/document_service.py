import os
import tempfile
import uuid
from pathlib import Path

from fastapi import HTTPException
from langchain_core.documents import Document as LcDocument
from sqlalchemy.orm import Session

from app.infra.minio import delete_object, upload_bytes
from app.models import Chunk, Document, KnowledgeBase
from app.rag.loader import load as parse_file
from app.rag.splitter import text_splitter
from app.rag.vector_store import delete_by_ids, store_documents
from app.schemas.document import DocumentUpdate

def _build_chunks(
    raw_docs: list[LcDocument], kb: KnowledgeBase, doc: Document
) -> list[LcDocument]:
    # 使用文本分割器将原始文档分割成多个文档块
    chunks = text_splitter.split_documents(raw_docs)
    result = []
    # 遍历每个文档块
    for i, chunk in enumerate(chunks):
        # 为每个文档块创建元数据，包括用户ID、知识库信息、文档信息和块索引等
        metadata = {
            "user_id": doc.user_id,              # 用户ID
            "knowledge_base_id": kb.id,           # 知识库ID
            "knowledge_base_name": kb.name,       # 知识库名称
            "document_id": doc.id,                # 文档ID
            "document_name": doc.name,            # 文档名称
            "chunk_index": i,                     # 当前块的索引
        }
        # 创建新的LcDocument对象，包含页面内容和元数据，并添加到结果列表
        result.append(LcDocument(page_content=chunk.page_content, metadata=metadata))
    return result

def upload_document(
    db: Session, user_id: int, knowledge_base_id: int, filename: str, data: bytes
) -> Document:
    # 检查知识库是否存在且属于当前用户
    kb = db.get(KnowledgeBase, knowledge_base_id)
    if kb is None or kb.user_id != user_id:
        raise HTTPException(status_code=404, detail="知识库不存在")

    # 获取文件扩展名，默认为txt
    ext = Path(filename).suffix.lstrip(".").lower() or "txt"
    # 生成MinIO存储键
    minio_key = f"{user_id}/{knowledge_base_id}/{uuid.uuid4().hex}.{ext}"

    # 创建文档记录
    doc = Document(
        user_id=user_id,
        knowledge_base_id=knowledge_base_id,
        name=filename,
        minio_key=minio_key,
        file_size=len(data),
        file_type=ext,
        status="processing",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    tmp_path = None
    try:
        # 上传文件到MinIO
        upload_bytes(minio_key, data)

        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        # 解析文件内容
        raw_docs = parse_file(tmp_path)
        # 构建文档块
        chunks = _build_chunks(raw_docs, kb, doc)
        if not chunks:
            raise HTTPException(status_code=400, detail="文档解析后无有效内容")

        # 存储文档向量
        vector_ids = store_documents(chunks)

        # 保存文档块到数据库
        db.add_all(
            [
                Chunk(
                    document_id=doc.id,
                    chunk_index=c.metadata["chunk_index"],
                    content=c.page_content,
                )
                for c in chunks
            ]
        )
        # 更新文档状态
        doc.chunk_count = len(chunks)
        doc.vector_ids = vector_ids
        doc.status = "done"
        db.commit()
        db.refresh(doc)
        return doc
    except Exception:
        try:
            doc.status = "failed"
            db.commit()
        except Exception:
            db.rollback()
        try:
            delete_object(minio_key)
        except Exception:
            pass
        raise
    finally:
        if tmp_path and os.path.exists(tmp_path):
        # 处理异常情况
            os.unlink(tmp_path)

def list_documents(
    db: Session, user_id: int, knowledge_base_id: int
) -> list[Document]:
    if db.get(KnowledgeBase, knowledge_base_id) is None:
        # 检查知识库是否存在，不存在则抛出404异常
        raise HTTPException(status_code=404, detail="知识库不存在")
    # 查询符合条件的文档，并按ID降序排列
    return (
        db.query(Document)
        .filter(
            Document.user_id == user_id,
            Document.knowledge_base_id == knowledge_base_id,
        )
        .order_by(Document.id.desc())
        .all()
    )

def _get_owned_doc(
    db: Session, user_id: int, knowledge_base_id: int, document_id: int
) -> Document:
    # 查询符合条件的文档
    doc = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == user_id,
            Document.knowledge_base_id == knowledge_base_id,
        )
        .first()
    )
    # 如果文档不存在，抛出404异常
    if doc is None:
        raise HTTPException(status_code=404, detail="文档不存在")
    return doc

def rename_document(
    db: Session, user_id: int, knowledge_base_id: int, document_id: int,
    payload: DocumentUpdate,
) -> Document:
    doc = _get_owned_doc(db, user_id, knowledge_base_id, document_id)
    if payload.name is not None:
        doc.name = payload.name
    db.commit()
    db.refresh(doc)
    return doc

def delete_document(
    db: Session, user_id: int, knowledge_base_id: int, document_id: int
) -> None:
    doc = _get_owned_doc(db, user_id, knowledge_base_id, document_id)

    if doc.vector_ids:
        delete_by_ids(doc.vector_ids)
    db.query(Chunk).filter(Chunk.document_id == doc.id).delete()
    db.delete(doc)
    db.commit()

    try:
        delete_object(doc.minio_key)
    except Exception:
        pass