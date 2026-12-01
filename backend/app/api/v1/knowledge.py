from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models import Document, User
from app.schemas.document import (
    KnowledgeBaseCreate,
    KnowledgeBaseResponse,
    KnowledgeBaseUpdate,
)
from app.services import knowledge_service

router = APIRouter(prefix="/knowledge", tags=["知识库"])

def _count_map(db: Session, user_id: int) -> dict[int, int]:
    # 查询指定用户在不同知识库中的文档数量
    rows = (
        db.query(Document.knowledge_base_id, func.count(Document.id))
        .filter(Document.user_id == user_id)
        .group_by(Document.knowledge_base_id)
        .all()
    )
    # 将查询结果转换为字典格式返回
    return {kb_id: n for kb_id, n in rows}

# 路由处理函数，用于创建新的知识库
# 响应模型为 KnowledgeBaseResponse 类型
@router.post("", response_model=KnowledgeBaseResponse)
def create_kb(
    payload: KnowledgeBaseCreate,  # 请求体参数，包含创建知识库所需的数据
    user: User = Depends(get_current_user),  # 当前用户信息，通过依赖注入获取
    db: Session = Depends(get_db),  # 数据库会话，通过依赖注入获取
):
    # 调用知识库服务的创建方法，传入数据库会话、用户ID和请求数据
    # 返回创建结果
    return knowledge_service.create_knowledge_base(db, user.id, payload)

# 路由处理函数：获取用户的知识库列表
# 使用 GET 方法，响应模型为 KnowledgeBaseResponse 的列表
@router.get("", response_model=list[KnowledgeBaseResponse])
def list_kb(
    user: User = Depends(get_current_user),  # 依赖注入：获取当前登录用户
    db: Session = Depends(get_db),          # 依赖注入：获取数据库会话
):
    # 调用知识库服务，获取当前用户的所有知识库
    kbs = knowledge_service.list_knowledge_bases(db, user.id)
    # 获取每个知识库的文档数量统计
    counts = _count_map(db, user.id)
    result = []  # 初始化结果列表
    # 遍历知识库列表，构建响应数据
    for kb in kbs:
        # 将知识库对象转换为响应模型
        item = KnowledgeBaseResponse.model_validate(kb)
        # 添加文档数量到响应项中
        item.document_count = counts.get(kb.id, 0)
        result.append(item)
        # 将处理后的项添加到结果列表
    return result
    # 返回处理后的结果列表

# 获取指定知识库详情的API端点
@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)  # 使用GET方法，路径参数为kb_id，返回类型为KnowledgeBaseResponse
def get_kb(
    kb_id: int,  # 知识库ID，整数类型
    user: User = Depends(get_current_user),  # 依赖注入当前用户信息
    db: Session = Depends(get_db),  # 依赖注入数据库会话
):
    # 通过知识库服务获取知识库信息
    kb = knowledge_service.get_knowledge_base(db, user.id, kb_id)
    # 将知识库信息转换为响应模型
    item = KnowledgeBaseResponse.model_validate(kb)
    # 查询并设置该知识库下的文档数量
    item.document_count = (
        db.query(Document)
        .filter(Document.knowledge_base_id == kb_id, Document.user_id == user.id)
        .count()
    )
    # 返回包含文档数量的知识库信息
    return item

# 使用路由装饰器定义一个PUT请求接口，用于更新知识库
# 路径参数为kb_id，返回类型为KnowledgeBaseResponse
@router.put("/{kb_id}", response_model=KnowledgeBaseResponse)
def update_kb(
    kb_id: int,  # 知识库ID，路径参数
    payload: KnowledgeBaseUpdate,  # 更新知识库的数据模型
    user: User = Depends(get_current_user),  # 当前用户信息，通过依赖注入获取
    db: Session = Depends(get_db),  # 数据库会话，通过依赖注入获取
):
    # 调用知识库服务层的update_knowledge_base方法，更新知识库
    # 参数包括数据库会话、用户ID、知识库ID和更新数据
# 路由删除请求，用于删除知识库
    return knowledge_service.update_knowledge_base(db, user.id, kb_id, payload)

@router.delete("/{kb_id}")  # 知识库ID，整数类型
def delete_kb(  # 当前用户信息，依赖get_current_user函数获取
    kb_id: int,  # 数据库会话，依赖get_db函数获取
    user: User = Depends(get_current_user),
    # 调用知识库服务删除指定知识库
    db: Session = Depends(get_db),
    # 返回删除成功的消息
):
    knowledge_service.delete_knowledge_base(db, user.id, kb_id)
    return {"message": "已删除"}