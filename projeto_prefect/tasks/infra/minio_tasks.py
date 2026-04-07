from prefect import task
from minio import Minio
from urllib.parse import urlparse

from utils.config import (
    MINIO_ENDPOINT,
    MINIO_ACCESS_KEY,
    MINIO_SECRET_KEY,
)


@task(name="create-minio-buckets")
def create_minio_buckets():

    # Remove http:// ou https:// pois o client Minio espera só host:port
    parsed = urlparse(MINIO_ENDPOINT)
    endpoint = parsed.netloc or parsed.path

    client = Minio(
        endpoint,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=parsed.scheme == "https",
    )

    buckets = ["bronze", "silver", "gold"]

    for bucket in buckets:
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)
            print(f"✅ Bucket criado: {bucket}")
        else:
            print(f"ℹ️ Bucket já existe: {bucket}")