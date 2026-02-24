# POC-Datalake-Open-Source

Este projeto é uma **prova de conceito de um datalake open source** utilizando **Docker, MinIO, Trino, Hive, Postgres e Prefect**. Ele permite ingestão, processamento e consulta de dados em um ambiente totalmente containerizado.

---

## 🔹 Pré-requisitos

Antes de começar, você precisa ter instalado:

* **Docker** (versão recente)
* **Visual Studio Code** 
* **Git**
* **Python 3.10.0** (para rodar Prefect localmente, se necessário)
---

## 🔹 Clonando o repositório

```bash
git clone https://github.com/seu-usuario/POC-Datalake-Open-Source.git
cd POC-Datalake-Open-Source
```

---

## 🔹 Estrutura do projeto

```text
POC-Datalake-Open-Source/
│
├─ docker/                  # Dockerfiles e scripts de inicialização
│  ├─ config
│  ├─ ├─ core-site.xml
│  ├─ ├─ hive-site.xml
│  ├─ hadoop                # Biblioteca necessária para comunicação trino x hive (configurar manualmente)
│  ├─ hive                  # Biblioteca necessária para comunicação trino x hive (configurar manualmente)
│  ├─ jars
│  ├─ minio_data            # Dados em parquet no bucket. Configurar manualmente ou rodar pipeline prefect para criação
│  ├─ trino                 # Arquivos de configurção da comunicação trino x hive     
│  ├─ docker-compose.yml
│  ├─ Dockerfile
│  ├─ init_pg_hba.sh
│  ├─ init-postgres.sql     # Criação das bases de dados do hive e do prefect
│  ├─ postgres.conf         # Criação das bases de dados do hive e do prefect
│  ├─ wait-for-postgres.sh
│
├─ projeto_prefect/         # Fluxos e tasks do Prefect
├─ venv/                    # Ambiente virtual Python
├─ README.md
```

---

## 🔹 Configurando o ambiente Python (Prefect)

Para usar o prefect e o DBT localmente:

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar o ambiente virtual
# Windows (Git Bash ou PowerShell)
source venv/Scripts/activate
# Linux / macOS
source venv/bin/activate

# Instalar dependências do Prefect
pip install -r projeto_prefect/requirements.txt
```

💡 **Dica:** Sempre ative o `venv` antes de rodar qualquer fluxo Prefect.

---

## 🔹 Preparando scripts e pastas auxiliares

O Hive depende do Postgres, então precisamos garantir que o script `wait-for-postgres.sh` e `init_pg_hba.sh` está no lugar certo:

```bash
# Caminho esperado dentro do projeto:
docker/wait-for-postgres.sh
docker/init_pg_hba.sh


# Permissões de execução (Linux / Git Bash)
chmod +x docker/wait-for-postgres.sh
chmod +x docker/init_pg_hba.sh
sed -i 's/\r$//' docker/wait-for-postgres.sh #Limpeza de caracteres em branco
```

As pastas hadoop e hive devem ser incluídas manualmente no projeto para subir corretamente o container. 
O hive foi montado com algumas configurações específicas para atender aos requsitos de comunicação entre o Trino e o MiniO, por isso é necessário a confguração dessas bibliotecas específicas manualmente. 

As versões necessárias estão disponíveis nesse [link](https://drive.google.com/drive/folders/1hesT_iGxd1yVSPZ1Xca3qo42sjo7DH4_?usp=sharing)

---

## 🔹 Rodando o projeto com Docker

### Construir e subir os containers

```bash
cd docker
docker compose up -d --build
```

### Verificar se os serviços estão ativos

```bash
docker compose ps
```

Você deve ver containers como:

* `minio`
* `trino`
* `hive-metastore-db`
* `hive-metastore`
* `postgres`
* `prefect`

### Acessando serviços

| Serviço | URL                                            | Observações                                       |
| ------- | ---------------------------------------------- | ------------------------------------------------- |
| MinIO   | [http://localhost:9000](http://localhost:9000) | Usuário e senha definidos no `docker-compose.yml` |
| Trino   | [http://localhost:8080](http://localhost:8080) | Usado para consultar o Hive e outros data sources |
| Prefect | [http://localhost:4200](http://localhost:4200) | UI, se estiver usando Prefect Server              |

---

## 🔹 Limpando tudo

Se precisar resetar containers e volumes:

```bash
docker compose down -v --remove-orphans
```

⚠️ **Atenção:** Isso remove todos os volumes e dados persistentes (inclusive MinIO e Hive).

---

## 🔹 Testando a ingestão

O pipeline no prefect foi criado utilizando pyspark. Para rodar o pyspark localmente, ele exige a configuração do hadoop da versão 3.3.5 localmente no Windows.
No linux, infelizmente não sei como seria essa parte 😅

1. Crie uma pasta chamada hadoop no disco C e insira o conteúdo desse [link](https://drive.google.com/drive/folders/1nLsEowKrM-4r0fSZLiGkag1saH0iL7LU?usp=sharing)

Para rodar a pipeline completa do prefect até a etapa de criação das tabelas externas (Camada Raw do Lake):
1. Crie uma pasta tmp na raiz do projeto.
2. Dentro da pasta tmp, coloque os arquivos disponíveis nesse [link](https://drive.google.com/drive/folders/1Fng60JlF_STAPwAxAdKAsumAHgyrno7D?usp=sharing), exatamente na mesma estrutura
3. Abra o arquivo flow_cnpj.py (POC-Datalake-Open-Source\projeto_prefect\flows\flow_cnpj.py)
4. Descomente a execução no final do arquivo que chama o flow `flow_cnpj`
5. Execute o fluxo do Prefect com o seguinte comando: `python -m projeto_prefect.flows.flow_cnpj`

Esse processo irá realizar a extração de todos os dados, transformar em .parquet e salvar no MiniO no bucket raw.

Caso você já tenha o conteúdo da pasta minio_data pré configurado, será necessário apenas criar as tabelas externas no trino:

1. Abra o arquivo flow_cnpj.py (POC-Datalake-Open-Source\projeto_prefect\flows\flow_cnpj.py)
4. Descomente a execução no final do arquivo que chama o flow `create_schema_and_table`
5. Execute o fluxo do Prefect com o seguinte comando: `python -m projeto_prefect.flows.flow_cnpj`

---

## 🔹 Configurando o DBT

---

## 🔹 Observações importantes

* O Hive usa Postgres como Metastore, portanto **não remova o serviço do Postgres**, ele é compartilhado com Prefect.
* O Hive foi configurado sem o Derby pois o **Trino e MinIO não funcionarariam corretamente com ele**.
