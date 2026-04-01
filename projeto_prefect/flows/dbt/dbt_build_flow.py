from prefect import flow
from tasks.dbt.dbt_tasks import dbt_build_task


@flow(name="dbt-build-flow")
def dbt_build_flow():

    dbt_build_task()


if __name__ == "__main__":
    dbt_build_flow()