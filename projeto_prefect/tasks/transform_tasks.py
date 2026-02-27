from prefect import task
import os
from pyspark.sql.functions import size, array, input_file_name, col
from pyspark.storagelevel import StorageLevel
from math import ceil
from projeto_prefect.utils.spark_utils import get_spark_session
from projeto_prefect.utils.schema_utils import load_spark_schema
from projeto_prefect.utils.csv_validation import validate_csv_structure
from projeto_prefect.utils.config import BASE_TMP_DIR
from projeto_prefect.utils.config import (
    MINIO_BUCKET_RAW
)

@task
def spark_csv_to_parquet_with_schema(csv_paths: list[str], base: str) -> str:
    """
    Lê CSV sem header com Spark, aplica schema via metadata
    e grava Parquet na camada RAW (local).
    """
    spark = get_spark_session()

    schema, delimiter = load_spark_schema(
        schema_path="projeto_prefect/metadata/schemas.yml",
        base=base
    )

    df = (
        spark.read
        .option("header", "false")
        .option("delimiter", delimiter)
        .option("encoding", "ISO-8859-1")
        .option("quote", '"')          # 👈 importante
        .option("escape", '"')         # 👈 trata aspas internas
        .option("multiLine", "true")  # Receita normalmente não usa quebra interna
        .schema(schema)
        .csv(csv_paths)
    )

     # 🔎 Adiciona coluna com caminho completo do arquivo
    df = df.withColumn("source_file", input_file_name())

    output_path = f"s3a://{MINIO_BUCKET_RAW}/cnpj/{base}/"

    df = df.repartition(20)
    
    (
        df.write
        .mode("overwrite")
        .parquet(output_path)
    )

    # print(f"[{base}] Parquet gerado em {output_dir}")
    # return output_dir
    print(f"[{base}] Parquet gravado no MinIO em {output_path}")
    return output_path



@task
def spark_csv_to_parquet_with_schema_partitioned(csv_paths: list[str], base: str, partition: str) -> str:
    """
    Lê CSV sem header com Spark, aplica schema via metadata
    e grava Parquet na camada RAW particionando pelo parâmetro partition.
    """
    spark = get_spark_session()

    schema, delimiter = load_spark_schema(
        schema_path="projeto_prefect/metadata/schemas.yml",
        base=base
    )

    df = (
        spark.read
        .option("header", "false")
        .option("delimiter", delimiter)
        .option("encoding", "ISO-8859-1")
        .option("quote", '"')
        .option("escape", '"')
        .option("multiLine", "true")
        .schema(schema)
        .csv(csv_paths)
    )

    # 🔎 Adiciona coluna com caminho completo do arquivo
    df = df.withColumn("source_file", input_file_name())

    # 🔎 Remove possíveis UFs nulas (opcional mas recomendado)
    #df = df.filter(col(partition).isNotNull())

    output_path = f"s3a://{MINIO_BUCKET_RAW}/cnpj/{base}/"

    # 🔥 IMPORTANTE:
    # repartition pela coluna de partição melhora distribuição física
    df = df.repartition(partition)

    (
        df.write
        .mode("overwrite")
        .partitionBy(partition)
        .parquet(output_path)
    )

    print(f"[{base}] Parquet particionado por UF gravado em {output_path}")
    return output_path