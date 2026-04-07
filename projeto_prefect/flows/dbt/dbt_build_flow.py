from prefect import flow
from tasks.dbt.dbt_tasks import dbt_build_task


@flow(name="dbt-build-flow")
def dbt_build_flow():

    result = dbt_build_task()

    return result