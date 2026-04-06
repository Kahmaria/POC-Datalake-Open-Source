import time
import requests


class TrinoError(Exception):
    pass


class TrinoClient:
    def __init__(self, host: str, user: str, catalog: str = "hive", timeout: int = 30):
        self.host = host.rstrip("/")
        self.user = user
        self.catalog = catalog
        self.timeout = timeout
        self._headers = {
            "X-Trino-User": self.user,
            "X-Trino-Catalog": self.catalog,
        }

    def _poll(self, first_response: dict) -> tuple[list, list[str]]:
        data = first_response
        rows = []
        columns = []

        while True:
            if "columns" in data and not columns:
                columns = [c["name"] for c in data["columns"]]
            if "data" in data:
                rows.extend(data["data"])

            state = data.get("stats", {}).get("state", "")
            if state == "FAILED":
                error = data.get("error", {})
                msg = error.get("message", "Erro desconhecido no Trino")
                raise TrinoError(msg)

            next_uri = data.get("nextUri")
            if not next_uri:
                break

            time.sleep(0.2)
            resp = requests.get(next_uri, headers=self._headers, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()

        return rows, columns

    def _is_readonly(self, sql: str) -> bool:
        first_word = sql.strip().split()[0].upper()
        return first_word in ("SELECT", "SHOW", "DESCRIBE", "EXPLAIN", "WITH")

    def execute(self, sql: str) -> tuple[list[dict], list[str]]:
        """
        Executa uma query SQL e retorna (lista de dicts, lista de colunas).
        Rejeita queries de escrita (INSERT, UPDATE, DELETE, DROP, etc.).
        """
        if not self._is_readonly(sql):
            raise TrinoError(
                f"Apenas queries de leitura são permitidas. "
                f"Comando recebido: {sql.strip().split()[0].upper()}"
            )

        resp = requests.post(
            f"{self.host}/v1/statement",
            headers=self._headers,
            data=sql,
            timeout=self.timeout,
        )
        resp.raise_for_status()

        rows, columns = self._poll(resp.json())

        rows_as_dicts = [dict(zip(columns, row)) for row in rows]
        return rows_as_dicts, columns

    def describe_table(self, schema: str, table: str) -> list[dict]:
        """Retorna a lista de colunas da tabela com nome e tipo."""
        rows, _ = self.execute(f"DESCRIBE {self.catalog}.{schema}.{table}")
        return rows
