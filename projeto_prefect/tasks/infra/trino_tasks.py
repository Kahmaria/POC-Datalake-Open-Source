from prefect import task
import trino

from utils.config import (
    TRINO_HOST,
    TRINO_PORT,
    TRINO_USER,
    TRINO_CATALOG,
)


def get_trino_connection():
    return trino.dbapi.connect(
        host=TRINO_HOST,
        port=TRINO_PORT,
        user=TRINO_USER,
        catalog=TRINO_CATALOG,
    )


@task(name="create-trino-schemas")
def create_trino_schemas():

    schemas = ["bronze", "silver", "gold"]

    conn = get_trino_connection()
    cursor = conn.cursor()

    for schema in schemas:
        query = f"""
        CREATE SCHEMA IF NOT EXISTS {TRINO_CATALOG}.{schema}
        WITH (
            location = 's3a://{schema}/'
        )
        """

        cursor.execute(query)
        print(f"✅ Schema garantido: {schema}")

    cursor.close()
    conn.close()