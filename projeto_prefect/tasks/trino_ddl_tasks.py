from prefect import task
from projeto_prefect.utils.trino_client import get_trino_connection
import yaml
from pathlib import Path

@task
def create_trino_schema(schema_name: str, location: str):
    conn = get_trino_connection()
    cursor = conn.cursor()

    sql = f"""
    CREATE SCHEMA IF NOT EXISTS hive.{schema_name}
    WITH (
        location = '{location}'
    )
    """

    cursor.execute(sql)
    cursor.fetchall()

    print(f"Schema hive.{schema_name} garantido")

def load_table_columns(schema_path: Path, table_name: str) -> list[str]:
    with open(schema_path, "r", encoding="utf-8") as f:
        schemas = yaml.safe_load(f)

    if table_name not in schemas:
        raise ValueError(f"Tabela '{table_name}' não encontrada no schema")

    return [col["name"] for col in schemas[table_name]["columns"]]

@task
def create_raw_table(
    schema_name: str,
    table_name: str,
    external_location: str,
    partition: str = "",
):

    BASE_DIR = Path(__file__).resolve().parents[1]
    schema_path = BASE_DIR / "metadata" / "schemas.yml"

    columns = load_table_columns(schema_path, table_name)

      # 🔎 Colunas técnicas da camada RAW
    technical_columns = [
        "source_file",
    ]

    all_columns = columns + technical_columns

    # 🔥 Se houver partição, garantir que ela seja a última coluna
    if partition:
        if partition not in all_columns:
            raise ValueError(
                f"Coluna de partição '{partition}' não encontrada nas colunas da tabela."
            )

        # Remove a coluna da posição original
        all_columns = [c for c in all_columns if c != partition]

        # Adiciona no final
        all_columns.append(partition)

    
    conn = get_trino_connection(schema=schema_name)
    cursor = conn.cursor()

    cols_sql = ",\n    ".join([f"{c} VARCHAR" for c in all_columns])

    if partition:

        sql = f"""
        CREATE TABLE IF NOT EXISTS hive.{schema_name}.{table_name} (
            {cols_sql}
        )
        WITH (
            external_location = '{external_location}',
            format = 'PARQUET',
            partitioned_by = ARRAY['{partition}']
            )
        """
    else:  

        sql = f"""
        CREATE TABLE IF NOT EXISTS hive.{schema_name}.{table_name} (
            {cols_sql}
        )
        WITH (
            external_location = '{external_location}',
            format = 'PARQUET'
        )
        """   

    cursor.execute(sql)

    if partition:
        sync_sql = f"""
        CALL hive.system.sync_partition_metadata(
            '{schema_name}',
            '{table_name}',
            'FULL'
        )
        """
        cursor.execute(sync_sql)

    cursor.fetchall()

    print(f"Tabela hive.{schema_name}.{table_name} criada com sucesso")
