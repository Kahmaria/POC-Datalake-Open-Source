from prefect import task
import subprocess


@task(log_prints=True)
def run_dbt_command(command: list[str]):

    print(f"Running command: {' '.join(command)}")

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise Exception("DBT command failed")