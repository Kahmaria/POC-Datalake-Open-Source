import trino
from projeto_prefect.utils.config import TRINO_HOST, TRINO_PORT, TRINO_USER, TRINO_CATALOG

def run_query(sql):
    conn = trino.dbapi.connect(
        host=TRINO_HOST,
        port=TRINO_PORT,
        user=TRINO_USER,
        catalog=TRINO_CATALOG,
    )
    cur = conn.cursor()
    cur.execute(sql)
    conn.close()
