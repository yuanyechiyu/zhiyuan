import redis

from app.core.config import settings

# 定义一个名为 _client 的全局变量，用于存储 Redis 客户端实例
# 该变量的类型为 redis.Redis 或 None，初始值为 None
_client: redis.Redis | None = None

def get_redis() -> redis.Redis:

    """
    获取Redis客户端实例的函数

    该函数使用单例模式，确保全局只有一个Redis客户端实例。
    如果客户端实例尚未创建，则会根据配置的URL创建一个新的Redis客户端。

    Returns:
        redis.Redis: Redis客户端实例，已配置为返回字符串响应
    """
    global _client  # 声明使用全局变量_client存储Redis客户端实例
    if _client is None:  # 检查客户端实例是否已创建
        # 从URL创建Redis客户端实例，并设置decode_responses=True以自动解码响应为字符串
        _client = redis.Redis.from_url(settings.redis_url,decode_responses=True)
    return _client  # 返回Redis客户端实例
