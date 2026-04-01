with est as (
    select * from {{ ref('stg_cnpj_estabelecimentos') }}
),

soc as (
    select * from {{ ref('stg_cnpj_socios') }}
),

qtd_est as (
    select cnpj_basico, count(*) as quantidade_estabelecimentos
    from est
    group by 1
),

qtd_soc as (
    select cnpj_basico, count(*) as quantidade_socios
    from soc
    group by 1
)

select
    e.cnpj_basico,
    e.situacao_cadastral,
    e.data_inicio_atividade,
    qe.quantidade_estabelecimentos,
    qs.quantidade_socios,
    year(e.data_inicio_atividade) as ano,
    month(e.data_inicio_atividade) as mes
from est e
left join qtd_est qe on e.cnpj_basico = qe.cnpj_basico
left join qtd_soc qs on e. cnpj_basico = qs.cnpj_basico