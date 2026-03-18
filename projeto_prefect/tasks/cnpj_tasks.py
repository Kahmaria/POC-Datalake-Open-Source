from prefect import task
from tasks.dbt_tasks import run_dbt_command


# -------------------------
# FASE 1
# -------------------------
@task
def build_sem_estabelecimentos():

    run_dbt_command.fn([
        "dbt",
        "build",
        "--exclude",
        "stg_cnpj_estabelecimentos+"
    ])


# -------------------------
# FASE 2
# -------------------------
@task
def run_estabelecimentos_por_uf(uf: str):

    run_dbt_command.fn([
        "dbt",
        "run",
        "-s",
        "stg_cnpj_estabelecimentos",
        "--vars",
        f'{{uf: "{uf}"}}'
    ])


# -------------------------
# FASE 3
# -------------------------
@task
def build_dependentes_estabelecimentos():

    run_dbt_command.fn([
        "dbt",
        "build",
        "-s",
        "stg_cnpj_estabelecimentos+",
        "--exclude",
        "stg_cnpj_estabelecimentos"
    ])