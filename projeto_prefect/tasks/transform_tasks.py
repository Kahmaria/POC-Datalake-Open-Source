from prefect import task
import os
from pyspark.sql.functions import size, array, input_file_name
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

def chunk(lst, size):
    for i in range(0, len(lst), size):
        yield lst[i:i+size]

# @task
# def spark_csv_to_parquet_with_schema(csv_paths: list[str], base: str) -> str:
#     """
#     Lê CSVs sem header em batches, valida linhas pelo número de colunas,
#     aplica schema via YAML e grava Parquet no MinIO.
#     """

#     spark = get_spark_session()

#     schema, delimiter = load_spark_schema(
#         schema_path="projeto_prefect/metadata/schemas.yml",
#         base=base
#     )

#     expected_cols = len(schema)

#     output_path = f"s3a://{MINIO_BUCKET_RAW}/cnpj/{base}/"
#     rejected_path = "s3a://raw/estabelecimentos_rejeitados/"

#     for i, batch in enumerate(chunk(csv_paths, 4), start=1):
#         print(f"[{base}] Processando batch {i} com {len(batch)} arquivos")

#         df_raw = (
#             spark.read
#             .option("header", "false")
#             .option("delimiter", delimiter)
#             .option("encoding", "ISO-8859-1")
#             .option("quote", '"')
#             .option("escape", '"')
#             .option("multiLine", "true")
#             .csv(batch)
#             .withColumn("source_file", input_file_name())
#         )

#         # ✅ validação correta por linha
#         df_ok = df_raw.filter(size(array(*df_raw.columns)) == expected_cols)
#         df_bad = df_raw.filter(size(array(*df_raw.columns)) != expected_cols)

#         bad_count = df_bad.count()
#         print(f"[{base}] Registros rejeitados no batch {i}: {bad_count}")

#         if bad_count > 0:
#             (
#                 df_bad
#                 .write
#                 .mode("append")
#                 .parquet(rejected_path)
#             )

#         df_ok = df_ok.persist(StorageLevel.MEMORY_AND_DISK)

#         # aplica schema
#         df_final = spark.createDataFrame(df_ok.rdd, schema)
#         df_final = df_final.withColumn("source_file", input_file_name())
#         df_final = df_final.repartition(16)

#         (
#             df_final.write
#             .mode("append")
#             .parquet(output_path)
#         )

#         print(f"[{base}] Batch {i} gravado com sucesso")

#         df_ok.unpersist()

#     return output_path

# @task
# def spark_csv_to_parquet_with_schema(csv_paths: list[str], base: str) -> str:

#     spark = get_spark_session()

#     schema, delimiter = load_spark_schema(
#         schema_path="projeto_prefect/metadata/schemas.yml",
#         base=base
#     )

#     expected_columns = len(schema.fields)

#     # 1️⃣ Lê como texto bruto
#     df_raw = (
#         spark.read
#         .option("encoding", "ISO-8859-1")
#         .text(csv_paths)
#         .withColumn("source_file", input_file_name())
#     )

#     # 2️⃣ Valida estrutura
#     # df_valid = validate_csv_structure(
#     #     df_raw=df_raw,
#     #     expected_columns=expected_columns,
#     #     delimiter=delimiter,
#     #     base=base
#     # )
#     # breakpoint

#     # 3️⃣ Agora aplica schema
#     df_structured = (
#         spark.read
#         .option("header", "false")
#         .option("delimiter", delimiter)
#         .option("encoding", "ISO-8859-1")
#         .schema(schema)
#         .csv(
#             df_raw.select("value")
#                     .rdd
#                     .map(lambda r: r[0])
#         )
#     )

#     # Reanexa source_file
#     df_structured = df_structured.withColumn(
#         "source_file",
#         lit(base)
#     )

#     output_path = f"s3a://{MINIO_BUCKET_RAW}/cnpj/{base}/"

#     (
#         df_structured.write
#         .mode("overwrite")
#         .parquet(output_path)
#     )

#     print(f"[{base}] Parquet gravado no MinIO em {output_path}")

#     return output_path