from prefect import task
from pathlib import Path
import subprocess
import os


@task(name="dbt-build")
def dbt_build_task():

    REPO_ROOT = Path(__file__).resolve().parents[3]

    dbt_project_dir = REPO_ROOT / "cnpj_dbt"
    profiles_dir = REPO_ROOT / "dev"

    env = os.environ.copy()

    # força encoding correto
    env["PYTHONUTF8"] = "1"

    command = [
        "dbt",
        "build",
        "--full-refresh",
        "--project-dir",
        str(dbt_project_dir),
        "--profiles-dir",
        str(profiles_dir),
    ]

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="latin-1",  # ⭐ chave do sucesso no Windows
    )

    for line in process.stdout:
        print(line, end="")

    process.wait()

    if process.returncode != 0:
        raise RuntimeError("dbt build failed")