

with socio as (
    select * from {{ ref('stg_cnpj_socios') }}
),

pais as (
    select * from {{ ref('stg_cnpj_paises') }}
),

quali as (
    select * from {{ ref('stg_cnpj_qualificacoes') }}
)

select
    row_number() over () as id_socio,
    socio.cnpj_basico,
    socio.nome_razao_social_socio as nome_socio,
    socio.identificador_socio as tipo_socio,
    quali.qualificacao,
    pais.pais as pais_origem,
    socio.data_entrada_sociedade,
    socio.faixa_etaria
from socio
left join pais
    on socio.id_pais = pais.id_pais
left join quali
    on socio.qualificacao_socio = quali.id_qualificacao