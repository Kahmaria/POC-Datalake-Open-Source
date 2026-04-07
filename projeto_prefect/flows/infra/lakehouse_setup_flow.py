from prefect import flow

from tasks.infra.minio_tasks import create_minio_buckets
from tasks.infra.trino_tasks import create_trino_schemas


@flow(name="lakehouse-setup-flow")
def lakehouse_setup_flow():

    buckets_state = create_minio_buckets()

    schemas_state = create_trino_schemas(
        wait_for=[buckets_state]
    )

    return schemas_state


if __name__ == "__main__":
    lakehouse_setup_flow()