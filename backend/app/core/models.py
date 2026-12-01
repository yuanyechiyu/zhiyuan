from functools import lru_cache

from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings

from app.core.config import settings

# 聊天模型相关函数
@lru_cache  # 使用lru_cache装饰器缓存函数结果，避免重复初始化模型
def get_chat_model():
    """
    获取聊天模型实例
    使用lru_cache装饰器确保模型只初始化一次，后续调用直接返回缓存的实例
    返回:
        初始化好的聊天模型实例
    """
    return init_chat_model(
        model=f"openai:{settings.llm_chat_model}",  # 设置模型名称，格式为"openai:模型名称"
        api_key=settings.llm_chat_api_key,  # 设置API密钥
        base_url=settings.llm_chat_base_url,  # 设置API基础URL
    )



# 标题生成模型相关函数
@lru_cache  # 使用lru_cache装饰器缓存函数结果，避免重复初始化模型
def get_title_model():
    """
    获取标题生成模型实例
    使用lru_cache装饰器确保模型只初始化一次，后续调用直接返回缓存的实例
    返回:
        初始化好的标题生成模型实例
    """
    return init_chat_model(
        model=f"openai:{settings.llm_title_model}",  # 设置模型名称，格式为"openai:模型名称"
        api_key=settings.llm_title_api_key,  # 设置API密钥
        base_url=settings.llm_title_base_url,  # 设置API基础URL
    )



# 嵌入模型相关函数
@lru_cache  # 使用lru_cache装饰器缓存函数结果，避免重复初始化模型
def get_embedding_model():
    """
    获取嵌入模型实例
    使用lru_cache装饰器确保模型只初始化一次，后续调用直接返回缓存的实例
    返回:
        初始化好的嵌入模型实例
    """
    return init_embeddings(
        model=f"openai:{settings.embedding_model}",  # 设置模型名称，格式为"openai:模型名称"
        api_key=settings.embedding_api_key,  # 设置API密钥
        base_url=settings.embedding_base_url,  # 设置API基础URL
    )
