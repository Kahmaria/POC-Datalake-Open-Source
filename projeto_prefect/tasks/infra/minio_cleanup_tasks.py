from prefect import task
from minio import Minio

from utils.config import (
    MINIO_ENDPOINT,
    MINIO_ACCESS_KEY,
    MINIO_SECRET_KEY,
)


@task(name="clean-minio-buckets")
def clean_minio_buckets():

    client = Minio(
        MINIO_ENDPOINT.replace("http://", ""),
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )

    buckets = ["bronze", "silver", "gold"]

    for bucket in buckets:

        print(f"Limpando bucket: {bucket}")

        objects = client.list_objects(bucket, recursive=True)

        for obj in objects:
            client.remove_object(bucket, obj.object_name)