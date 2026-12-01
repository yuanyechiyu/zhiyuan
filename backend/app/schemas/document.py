from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class KnowledgeBaseCreate(BaseModel):
    # 知识库创建模型类，继承自BaseModel
    name: str = Field(..., min_length=1, max_length=128)  # 知识库名称，必填字段，字符串类型，长度限制在1-128个字符之间
    description: str | None = None  # 知识库描述，可选字段，字符串类型或None，默认值为None

class KnowledgeBaseUpdate(BaseModel):
    # 知识库更新模型类，用于存储知识库更新的相关信息
    name: str | None = None  # 知识库名称，可选字段，类型为字符串或None
    description: str | None = None  # 知识库描述，可选字段，类型为字符串或None

class KnowledgeBaseResponse(BaseModel):
    # 配置模型，允许从属性直接创建模型实例
    model_config = ConfigDict(from_attributes=True)
    # 知识库ID，整数类型
    id: int
    # 知识库名称，字符串类型
    name: str
    # 知识库描述，可选字符串类型，默认为None
    description: str | None = None
    # 文档数量，整数类型，默认为0
    document_count: int = 0
    # 创建时间，datetime类型
    created_at: datetime
    # 更新时间，datetime类型
    updated_at: datetime

class DocumentUpdate(BaseModel):
    # 文档更新模型类，继承自BaseModel
    # 用于表示文档更新时的数据结构
    name: str | None = None  # 文档名称，类型为字符串或None，默认值为None

class DocumentResponse(BaseModel):
    # 配置模型，允许从属性直接创建模型实例
    model_config = ConfigDict(from_attributes=True)
    # 文档ID，整数类型
    id: int
    # 所属知识库ID，整数类型
    knowledge_base_id: int
    # 文档名称，字符串类型
    name: str
    # 文件大小，整数类型（可能以字节为单位）
    file_size: int
    # 文件类型，字符串类型（如.pdf、.docx等）
    file_type: str
    # 文档状态，字符串类型（如"processing"、"completed"等）
    status: str
    # 文档分块数量，整数类型
    chunk_count: int
    # 文档创建时间，datetime类型
    created_at: datetime