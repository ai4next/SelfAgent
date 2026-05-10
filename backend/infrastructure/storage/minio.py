"""MinIO 对象存储封装"""
from __future__ import annotations

import io
from datetime import timedelta
from typing import BinaryIO

from minio import Minio

from common.config import settings


class StorageService:
    """对象存储服务"""

    def __init__(self):
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=False,
        )
        self._ensure_buckets()

    def _ensure_buckets(self):
        """确保所需bucket存在"""
        for bucket in [settings.minio_bucket_raw, settings.minio_bucket_processed]:
            if not self.client.bucket_exists(bucket):
                self.client.make_bucket(bucket)

    async def upload(self, bucket: str, object_name: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        """上传文件"""
        result = self.client.put_object(
            bucket,
            object_name,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
        )
        return f"{bucket}/{object_name}"

    async def download(self, bucket: str, object_name: str) -> bytes:
        """下载文件"""
        response = self.client.get_object(bucket, object_name)
        data = response.read()
        response.close()
        return data

    async def get_presigned_url(self, bucket: str, object_name: str, expires: int = 3600) -> str:
        """获取预签名URL（临时访问）"""
        return self.client.presigned_get_object(
            bucket,
            object_name,
            expires=timedelta(seconds=expires),
        )

    async def delete(self, bucket: str, object_name: str) -> None:
        """删除文件"""
        self.client.remove_object(bucket, object_name)

    async def build_path(self, avatar_id: str, filename: str, prefix: str = "raw") -> str:
        """构建存储路径"""
        import hashlib
        import time
        unique = f"{int(time.time())}_{filename}"
        hash_str = hashlib.md5(unique.encode()).hexdigest()[:8]
        return f"{prefix}/{avatar_id}/{hash_str}_{filename}"


# 全局单例（MinIO客户端是线程安全的）
storage_service = StorageService()