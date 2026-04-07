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


@task(name="drop-lakehouse-objects")
def drop_lakehouse_objects():

    schemas = ["bronze", "silver", "gold"]

    conn = get_trino_connection()
    cursor = conn.cursor()

    for schema in schemas:

        print(f"\n🔎 Lendo objetos do schema: {schema}")

        query = f"""
        SELECT table_name, table_type
        FROM hive.information_schema.tables
        WHERE table_schema = '{schema}'
        """

        cursor.execute(query)
        objects = cursor.fetchall()

        for table_name, table_type in objects:

            if table_type == "VIEW":
                drop_sql = f"DROP VIEW IF EXISTS hive.{schema}.{table_name}"

            else:  # BASE TABLE
                drop_sql = f"DROP TABLE IF EXISTS hive.{schema}.{table_name}"

            print(f"Dropping {table_type}: {schema}.{table_name}")
            cursor.execute(drop_sql)