from minio import Minio
from minio.error import S3Error
from django.conf import settings
import uuid

def get_minio_client():
    return Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )

def upload_file(file, folder="files"):
    """
    Загружает файл в MinIO, возвращает публичный URL.
    """
    client = get_minio_client()
    bucket = settings.MINIO_BUCKET

    # Создаём бакет, если его нет
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)

    # Генерируем уникальное имя файла
    ext = file.name.split(".")[-1]
    object_name = f"{folder}/{uuid.uuid4()}.{ext}"

    # Загружаем файл
    client.put_object(
        bucket,
        object_name,
        file.file,  # file – объект UploadedFile Django
        length=file.size,
        content_type=file.content_type or "application/octet-stream",
    )

    # Формируем URL
    url = f"http{'s' if settings.MINIO_SECURE else ''}://{settings.MINIO_ENDPOINT}/{bucket}/{object_name}"
    return url