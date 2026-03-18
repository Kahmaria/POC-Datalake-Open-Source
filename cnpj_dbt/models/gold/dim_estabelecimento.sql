select
    cnpj_completo,
    cnpj_basico,
    identificador_matriz_filial as tipo_estabelecimento,
    nome_fantasia,
    situacao_cadastral as situacao_estabelecimento,
    data_situacao_cadastral as data_situacao,
    cnae_fiscal_principal as cnae_principal,
    descricao_cnae as descricao_cnae_principal,
    tipo_logradouro,
    logradouro,
    numero,
    bairro,
    municipio,
    uf,
    pais,
    data_inicio_atividade,
    current_date as data_carga
from {{ ref('int_estabelecimento') }}