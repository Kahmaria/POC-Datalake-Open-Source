import json
import pandas as pd

from utils.config import settings
from utils.trino_client import TrinoClient, TrinoError

# Instância compartilhada — reutilizada por todas as tools
_client = TrinoClient(
    host=settings.trino_host,
    user=settings.trino_user,
    catalog=settings.trino_catalog,
    timeout=settings.trino_query_timeout,
)

# Armazena o último DataFrame em memória para a tool de gráficos poder reutilizar
last_df: pd.DataFrame | None = None


def execute_sql(query: str) -> str:
    """
    Executa uma query SQL SELECT no Trino (catálogo hive) e retorna o resultado
    como JSON string com chaves 'columns' e 'data'.

    Regras:
    - Use sempre hive.gold.* para consultas analíticas
    - Inclua LIMIT quando não souber o volume do resultado
    - Apenas SELECT é permitido — qualquer escrita será rejeitada
    - Se o resultado tiver mais de {max_rows} linhas, será truncado automaticamente

    Retorna JSON com: columns (list), data (list of dicts), truncated (bool), total_rows (int)
    """.format(max_rows=settings.trino_max_rows)

    global last_df

    try:
        rows, columns = _client.execute(query)
    except TrinoError as e:
        return json.dumps({"error": str(e), "sql": query})
    except Exception as e:
        return json.dumps({"error": f"Erro de conexão com o Trino: {str(e)}", "sql": query})

    total = len(rows)
    truncated = total > settings.trino_max_rows
    if truncated:
        rows = rows[: settings.trino_max_rows]

    last_df = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame(columns=columns)

    return json.dumps(
        {
            "columns": columns,
            "data": rows,
            "total_rows": total,
            "truncated": truncated,
            "warning": (
                f"Resultado truncado: exibindo {settings.trino_max_rows} de {total} linhas."
                if truncated
                else None
            ),
        },
        default=str,  # serializa dates e decimals
        ensure_ascii=False,
    )


def get_schema_info(table_fullname: str) -> str:
    """
    Retorna as colunas e tipos de uma tabela no formato hive.schema.tabela.
    Exemplos válidos: hive.gold.dim_empresa, hive.silver.int_estabelecimento

    Use quando precisar confirmar nomes de colunas antes de gerar SQL.
    """
    parts = table_fullname.strip().split(".")
    if len(parts) != 3:
        return json.dumps(
            {"error": "Formato inválido. Use: hive.schema.tabela (ex: hive.gold.dim_empresa)"}
        )

    _, schema, table = parts
    try:
        cols = _client.describe_table(schema, table)
        return json.dumps({"table": table_fullname, "columns": cols}, ensure_ascii=False)
    except TrinoError as e:
        return json.dumps({"error": str(e)})
