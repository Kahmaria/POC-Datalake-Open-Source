from prefect import flow

from tasks.infra.trino_cleanup_tasks import drop_lakehouse_objects
from tasks.infra.minio_cleanup_tasks import clean_minio_buckets


@flow(name="lakehouse-cleanup-flow")
def lakehouse_cleanup_flow():

    drop_lakehouse_objects()
    clean_minio_buckets()