{{ config(
    materialized='incremental',
    on_schema_change='sync_all_columns'
) }}

with empresa as (

    select 
    cnpj_basico,
	razao_social,
	natureza_juridica,
	qualificacao_responsavel,
	capital_social,
	porte_empresa,
	ente_federativo_responsavel
    FROM {{ ref('stg_cnpj_empresas') }}

),

estabelecimento as (

    select
        cnpj_basico,
        situacao_cadastral,
        motivo_situacao_cadastral,
        data_situacao_cadastral,
        data_inicio_atividade
    from {{ ref('stg_cnpj_estabelecimentos') }}

),

natureza as (

    select * from {{ ref('stg_cnpj_naturezas') }}

),

motivo as (

    select * from {{ ref('stg_cnpj_motivos') }}

),

estabelecimento_dedup as (

    select *
    from (
        select *,
               row_number() over (
                   partition by cnpj_basico
               ) as rn
        from estabelecimento
    )
    where rn = 1

)

select
    cnpj_basico,
	empresa.razao_social,
	empresa.natureza_juridica,
	empresa.qualificacao_responsavel,
	empresa.capital_social,
	empresa.porte_empresa,
	empresa.ente_federativo_responsavel,
    estabelecimento_dedup.situacao_cadastral,
    estabelecimento_dedup.data_inicio_atividade,
    estabelecimento_dedup.data_situacao_cadastral,
    natureza.natureza_juridica as natureza_juridica_descricao,
    motivo.motivo
from empresa
left join estabelecimento_dedup using (cnpj_basico)
left join natureza
    on empresa.natureza_juridica = natureza.id_natureza_juridica
left join motivo
    on estabelecimento_dedup.motivo_situacao_cadastral = motivo.id_motivo