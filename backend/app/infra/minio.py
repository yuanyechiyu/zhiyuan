from functools import lru_cache
from io import BytesIO

from minio import Minio

from app.core.config import settings

@lru_cache  # 使用lru_cache装饰器缓存函数结果，避免重复创建Minio客户端
def get_minio_client() -> Minio:  # 定义获取Minio客户端的函数，返回类型为Minio
    # 从配置中获取Minio服务的端点地址
    endpoint = settings.minio_endpoint
    secure = False  # 默认使用非安全连接
    # 检查端点是否使用https协议
    if endpoint.startswith("https://"):
        secure = True  # 设置为安全连接
        endpoint = endpoint[len("https://"):]  # 移除协议前缀
    # 检查端点是否使用http协议
    elif endpoint.startswith("http://"):
        endpoint = endpoint[len("http://"):]  # 移除协议前缀
    # 创建并返回Minio客户端实例
    return Minio(
        endpoint=endpoint,  # 处理后的端点地址
        access_key=settings.minio_access_key,  # 访问密钥
        secret_key=settings.minio_secret_key,   # 秘密密钥
        secure=secure,  # 是否使用安全连接
    )

def ensure_bucket() -> None:
    # 获取MinIO客户端实例
    client = get_minio_client()
    # 检查指定的存储桶是否存在
    if not client.bucket_exists(settings.minio_bucket):
        # 如果存储桶不存在，则创建存储桶
        client.make_bucket(settings.minio_bucket)

def upload_bytes(object_name: str,data: bytes, content_type: str | None = None) -> str:
    ensure_bucket()  # 确保存储桶存在
    client = get_minio_client()  # 获取MinIO客户端实例
    client.put_object(  # 使用put_object方法上传对象
        bucket_name=settings.minio_bucket,  # 指定存储桶名称
        object_name=object_name,  # 指定对象名称
        data=BytesIO(data),  # 将字节数据转换为BytesIO对象
        length=len(data),  # 指定数据长度
        content_type=content_type or "application/octet-stream",  # 设置内容类型，如果未提供则默认为二进制流
    )
    return object_name  # 返回上传后的对象名称

def download_bytes(object_name: str) -> bytes:
    # 获取MinIO客户端连接并下载指定对象
    response = get_minio_client().get_object(
        bucket_name=settings.minio_bucket,
        object_name=object_name,
    )
    try:
        # 读取并返回响应内容
        return response.read()
    finally:
        # 确保响应对象被正确关闭，释放连接资源
        response.close()
        response.release_conn()

def delete_object(object_name: str) -> None:
    get_minio_client().remove_object(
        bucket_name=settings.minio_bucket,  # MinIO存储桶名称
        object_name=object_name,  # 要删除的对象名称
    )
