
with estabelecimento as (
    select * from {{ ref('stg_cnpj_estabelecimentos') }}
),

municipio as (
    select * from {{ ref('stg_cnpj_municipios') }}
),

pais as (
    select * from {{ ref('stg_cnpj_paises') }}
),

cnae as (
    select * from {{ ref('stg_cnpj_cnaes') }}
)

select
    concat(estabelecimento.cnpj_basico, estabelecimento.cnpj_ordem, estabelecimento.cnpj_dv) as cnpj_completo,
    estabelecimento.*,
    municipio.municipio,
    pais.pais,
    cnae.descricao_cnae

from estabelecimento
left join municipio
    on estabelecimento.codigo_municipio = municipio.id_municipio
left join pais
    on estabelecimento.codigo_pais = pais.id_pais
left join cnae
    on estabelecimento.cnae_fiscal_principal = cnae.id_cnae