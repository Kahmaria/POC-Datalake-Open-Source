from prefect import task
from projeto_prefect.utils.minio_utils import get_minio_client, ensure_bucket_exists
from projeto_prefect.utils.trino_utils import run_query
from projeto_prefect.utils.config import MINIO_BUCKET_RAW
import os

@task
def enviar_para_minio(parquet_path: str, categoria: str):
    client = get_minio_client()
    ensure_bucket_exists(MINIO_BUCKET_RAW)

    # Percorre todos os arquivos parquet dentro da pasta
    for arquivo in os.listdir(parquet_path):
        caminho_arquivo = os.path.join(parquet_path, arquivo)
        if os.path.isfile(caminho_arquivo):
            # Cria um nome único no MinIO para cada arquivo
            object_name = f"cnpj/{categoria}/{arquivo}"
            client.fput_object(MINIO_BUCKET_RAW, object_name, caminho_arquivo)
            print(f"Arquivo enviado para MinIO: s3://{MINIO_BUCKET_RAW}/{object_name}")

@task
def criar_tabela_trino(categoria: str):
    sql = f"""
    CREATE TABLE IF NOT EXISTS hive.cnpj.{categoria} 
    WITH (
        external_location = 's3a://raw/cnpj/{categoria}/',
        format = 'PARQUET'
    )
    """
    run_query(sql)
    print(f"Tabela hive.cnpj.{categoria} criada/verificada no Trino.")
