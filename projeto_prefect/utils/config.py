import os
BASE_TMP_DIR = os.path.join(os.getcwd(), "tmp")

# Cria automaticamente se não existir
os.makedirs(BASE_TMP_DIR, exist_ok=True)

MINIO_ENDPOINT = "http://localhost:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"
MINIO_BUCKET_RAW = "raw"

TRINO_HOST = "localhost"
TRINO_PORT = 8080
TRINO_USER = "prefect"
TRINO_CATALOG = "hive"
TRINO_SCHEMA = "raw"

CNPJ_BASE_URL = "https://arquivos.receitafederal.gov.br/dados/cnpj/dados_abertos_cnpj/2025-06/"

# BASE_DIR = os.getcwd()
# BASE_TMP_DIR = os.path.join(BASE_DIR, "tmp")
