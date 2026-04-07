from prefect import flow

from flows.infra.lakehouse_setup_flow import lakehouse_setup_flow
from flows.infra.lakehouse_cleanup_flow import lakehouse_cleanup_flow
from flows.dbt.dbt_build_flow import dbt_build_flow


@flow(name="lakehouse-pipeline")
def lakehouse_pipeline(full_reset: bool = True):

    setup_state = lakehouse_setup_flow()

    if full_reset:
        lakehouse_cleanup_flow()
        
    dbt_state = dbt_build_flow()

    return dbt_state


if __name__ == "__main__":
    lakehouse_pipeline()