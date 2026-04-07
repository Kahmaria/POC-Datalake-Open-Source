{{ config(
    materialized='table',
    schema='bronze',
    properties={
        "format": "'PARQUET'",
        "partitioned_by": "ARRAY['uf']"
    }
) }}

WITH raw_table as (

    select
        cnpj_basico,
        uf
    from {{ source('cnpj', 'estabelecimentos') }}

),

sampled_keys as (

    select
        cnpj_basico,
        uf,
        row_number() over (
            partition by uf
            order by xxhash64(to_utf8(cnpj_basico))
        ) as rn
    from raw_table

),

filtered_keys as (

    select *
    from sampled_keys
    where rn <= {{ var("limite_por_uf", 10000) }}

),

base as (

    select s.*
    from {{ source('cnpj', 'estabelecimentos') }} s
    join filtered_keys k
        on s.cnpj_basico = k.cnpj_basico
       and s.uf = k.uf

)

   select
        cast(cnpj_basico as varchar) as cnpj_basico,
        cast(cnpj_ordem as varchar) as cnpj_ordem,
        cast(cnpj_dv as varchar) as cnpj_dv,
        cast(identificador_matriz_filial as integer) as identificador_matriz_filial,
        cast(nome_fantasia as varchar) as nome_fantasia,
        cast(situacao_cadastral as integer) as situacao_cadastral,

        case 
          when length(data_situacao_cadastral) < 8 then null
          else cast(date_parse(data_situacao_cadastral,'%Y%m%d') as date)
        end as data_situacao_cadastral,

        cast(motivo_situacao_cadastral as integer) as motivo_situacao_cadastral,
        cast(nome_cidade_exterior as varchar) as nome_cidade_exterior,
        cast(codigo_pais as integer) as codigo_pais,
        cast(date_parse(data_inicio_atividade,'%Y%m%d') as date) as data_inicio_atividade,
        cast(cnae_fiscal_principal as integer) as cnae_fiscal_principal,
        cast(cnae_fiscal_secundaria as varchar) as cnae_fiscal_secundaria,
        cast(tipo_logradouro as varchar) as tipo_logradouro,
        cast(logradouro as varchar) as logradouro,
        cast(numero as varchar) as numero,
        cast(complemento as varchar) as complemento,
        cast(bairro as varchar) as bairro,
        cast(cep as varchar) as cep,
        cast(codigo_municipio as integer) as codigo_municipio,
        cast(ddd_1 as varchar) as ddd_1,
        cast(telefone_1 as varchar) as telefone_1,
        cast(ddd_2 as varchar) as ddd_2,
        cast(telefone_2 as varchar) as telefone_2,
        cast(ddd_fax as varchar) as ddd_fax,
        cast(fax as varchar) as fax,
        cast(email as varchar) as email,
        cast(situacao_especial as varchar) as situacao_especial,
        cast(date_parse(data_situacao_especial,'%Y%m%d') as date) as data_situacao_especial,
        cast(uf as varchar) as uf

    from base