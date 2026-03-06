from prefect import flow
from projeto_prefect.tasks.extract_tasks import preparar_arquivos_local, listar_csv_local
from projeto_prefect.tasks.transform_tasks import spark_csv_to_parquet_with_schema, spark_csv_to_parquet_with_schema_partitioned
from projeto_prefect.tasks.trino_ddl_tasks import (
    create_trino_schema,
    create_raw_table
)

@flow(name="Ingestão CNPJ")
def flow_cnpj(arquivo, partition):
    base_dir = preparar_arquivos_local(arquivo)
    arquivos = listar_csv_local(base_dir)
    if partition:
        parquet_dir = spark_csv_to_parquet_with_schema_partitioned(arquivos, arquivo, partition)
    else: 
        parquet_dir = spark_csv_to_parquet_with_schema(arquivos, arquivo)

    print("Exibindo diretório parquet")
    print(parquet_dir)
    # 2. Schema
    create_trino_schema(
        schema_name="cnpj",
        location=f"s3a://raw/cnpj/"
    )

    # 3. Tabela RAW
    create_raw_table(
        schema_name="cnpj",
        table_name=arquivo,
        external_location=parquet_dir,
        partition=partition
    )


@flow
def create_schema_and_table(arquivo,partition):

    create_trino_schema(
        schema_name="cnpj",
        location=f"s3a://raw/cnpj/"
    )

    # 3. Tabela RAW
    create_raw_table(
        schema_name="cnpj",
        table_name=arquivo,
        external_location=f"s3a://raw/cnpj/{arquivo}/",
        partition=partition
    )

#Execução que chama o flow `flow_cnpj` (Faz a ingestão dos dados no formato .parquet no bucket do MiniO e cria as tabelas externas trino)
# if __name__ == "__main__":
#   arquivos = ['cnaes','empresas','motivos','municipios','naturezas','paises','qualificacoes','simples','socios']
#   for arquivo in arquivos:
#     flow_cnpj(arquivo)
#     flow_cnpj('estabelecimentos','uf')

#Execução que chama o flow `create_schema_and_table` que cria as tabelas externas no trino
# if __name__ == "__main__":
#     arquivos = ['cnaes','empresas','estabelecimentos','motivos','municipios','naturezas','paises','qualificacoes','simples','socios']
#     for arquivo in arquivos:
#         create_schema_and_table(arquivo)


# # Execução que chama o flow `flow_cnpj` (Faz a ingestão dos dados no formato .parquet no bucket do MiniO e cria as tabelas externas trino)
# if __name__ == "__main__":
#   #arquivos = ['estabelecimentos']
#   #for arquivo in arquivos:
#     flow_cnpj("estabelecimentos","uf")

# if __name__ == "__main__":
#     create_schema_and_table("estabelecimentos","uf")