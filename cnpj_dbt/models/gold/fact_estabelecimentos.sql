select
    concat(cnpj_basico, cnpj_ordem, cnpj_dv) as cnpj_completo,
    cnpj_basico,
    uf,
    codigo_municipio as municipio,
    cnae_fiscal_principal as cnae_principal,
    situacao_cadastral as status,
    year(data_inicio_atividade) as ano_inicio,
    month(data_inicio_atividade) as mes_inicio
from {{ ref('stg_cnpj_estabelecimentos') }}