from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.document import DocumentResponse, DocumentUpdate
from app.services import document_service

router = APIRouter(
    prefix="/knowledge/{knowledge_base_id}/documents", tags=["文档"]
)

@router.post("", response_model=DocumentResponse)  # 路由装饰器，处理POST请求，返回DocumentResponse类型响应
def upload(
    knowledge_base_id: int,  # 知识库ID参数，整数类型
    file: UploadFile = File(...),  # 上传文件参数，使用File(...)标记为必填文件
    user: User = Depends(get_current_user),  # 当前用户参数，通过依赖注入获取当前用户
    db: Session = Depends(get_db),  # 数据库会话参数，通过依赖注入获取数据库连接
):
    data = file.file.read()  # 读取上传文件的内容
    try:
        return document_service.upload_document(  # 调用文档服务上传文档
            db, user.id, knowledge_base_id, file.filename or "未命名", data  # 传递数据库、用户ID、知识库ID、文件名和数据
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@router.get("", response_model=list[DocumentResponse])
def list_docs(
    knowledge_base_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return document_service.list_documents(db, user.id, knowledge_base_id)

@router.patch("/{document_id}", response_model=DocumentResponse)
def rename_doc(
    knowledge_base_id: int,
    document_id: int,
    payload: DocumentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return document_service.rename_document(
        db, user.id, knowledge_base_id, document_id, payload
    )

@router.delete("/{document_id}")
def delete_doc(
    knowledge_base_id: int,
    document_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document_service.delete_document(db, user.id, knowledge_base_id, document_id)
    return {"message": "已删除"}