# from prefect import task
# import requests, os
# from bs4 import BeautifulSoup
# from prefect.utils.config import CNPJ_BASE_URL, BASE_TMP_DIR

# @task
# def listar_arquivos_empresas() -> list:
#     """
#     Faz scraping da página do mês e retorna uma lista:
#     ['Empresas0.zip', 'Empresas1.zip', ...]
#     """
#     print(f"Acessando {CNPJ_BASE_URL} ...")
#     resp = requests.get(CNPJ_BASE_URL)
#     resp.raise_for_status()

#     soup = BeautifulSoup(resp.text, "html.parser")

#     arquivos = []
#     for link in soup.find_all("a"):
#         nome = link.get("href")
#         if nome and nome.startswith("Empresas") and nome.endswith(".zip"):
#             arquivos.append(nome)

#     if not arquivos:
#         raise ValueError("Nenhum arquivo EmpresasX.zip encontrado no diretório!")

#     print(f"Arquivos encontrados: {arquivos}")
#     return arquivos


# @task
# def baixar_arquivo_empresas(nome_arquivo: str) -> str:
#     """
#     Faz o download de EmpresasX.zip e salva em /tmp/
#     """
#     url = f"{CNPJ_BASE_URL}{nome_arquivo}"
#     local_path = os.path.join(BASE_TMP_DIR, nome_arquivo)

#     print(f"Baixando {url}...")
#     resp = requests.get(url)
#     resp.raise_for_status()

#     with open(local_path, "wb") as f:
#         f.write(resp.content)

#     print(f"Arquivo salvo em {local_path}")
#     return local_path


from prefect import task
import os
import zipfile
from projeto_prefect.utils.config import BASE_TMP_DIR


@task
def preparar_arquivos_local(base: str) -> str:
    """
    Descompacta arquivos .zip da base e normaliza extensões para .csv
    Retorna o diretório final pronto para leitura.
    """
    base_dir = os.path.join(BASE_TMP_DIR, base)

    if not os.path.exists(base_dir):
        raise FileNotFoundError(f"Pasta da base '{base}' não encontrada: {base_dir}")

    zips = [f for f in os.listdir(base_dir) if f.lower().endswith(".zip")]

    if not zips:
        print(f"[{base}] Nenhum zip encontrado. Assumindo arquivos já preparados.")
        return base_dir

    for zip_name in zips:
        zip_path = os.path.join(base_dir, zip_name)
        print(f"[{base}] Descompactando {zip_path}")

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(base_dir)

    # Normaliza extensões
    for f in os.listdir(base_dir):
        full_path = os.path.join(base_dir, f)

        if os.path.isfile(full_path) and not f.lower().endswith(".zip"):
            nome_base, ext = os.path.splitext(f)

            if ext.lower() != ".csv":
                novo_nome = f"{nome_base}.csv"
                novo_path = os.path.join(base_dir, novo_nome)

                if os.path.exists(novo_path):
                    os.remove(novo_path)
                    print(f"Arquivo existente removido: {novo_nome}")

                os.rename(full_path, novo_path)
                print(f"Renomeado: {f} → {novo_nome}")

    return base_dir



@task
def listar_csv_local(base_dir: str) -> list[str]:
    """
    Lista arquivos CSV prontos para ingestão
    """
    arquivos = [
        os.path.join(base_dir, f)
        for f in os.listdir(base_dir)
        if f.lower().endswith(".csv")
    ]

    if not arquivos:
        raise ValueError(f"Nenhum CSV encontrado em {base_dir}")

    print("Arquivos CSV prontos para ingestão:")
    for a in arquivos:
        print(f" - {a}")

    return arquivos