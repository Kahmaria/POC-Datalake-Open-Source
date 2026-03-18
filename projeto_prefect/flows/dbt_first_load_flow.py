from prefect import flow

from tasks.cnpj_tasks import (
    build_sem_estabelecimentos,
    run_estabelecimentos_por_uf,
    build_dependentes_estabelecimentos,
)


@flow(name="dbt-first-load-cnpj")
def dbt_first_load():

    print("🚀 Fase 1 — modelos independentes")
    build_sem_estabelecimentos()

    print("\n🚀 Fase 2 + 3 — processamento por UF")

    UFS = [
    "AC","AL","AP","AM","BA","CE","DF","ES","GO","MA",
    "MT","MS","MG","PA","PB","PR","PE","PI","RJ","RN",
    "RS","RO","RR","SC","SP","SE","TO"
    ]
    for uf in UFS:

        print(f"\n=== UF {uf} ===")

        # carrega partição
        run_estabelecimentos_por_uf(uf)

        # roda downstreams daquela partição
        build_dependentes_estabelecimentos()

    print("\n✅ Carga completa finalizada")


if __name__ == "__main__":
    dbt_first_load()    