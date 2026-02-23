with source as (
        select * from {{ source('cnpj', 'socios') }}
  ),
  renamed as (
      select
          {{ adapter.quote("cnpj_basico") }},
        {{ adapter.quote("identificador_socio") }},
        {{ adapter.quote("nome_socio_razao_social") }},
        {{ adapter.quote("cpf_cnpj_socio") }},
        {{ adapter.quote("qualificacao_socio") }},
        {{ adapter.quote("data_entrada_sociedade") }},
        {{ adapter.quote("codigo_pais") }},
        {{ adapter.quote("cpf_representante_legal") }},
        {{ adapter.quote("nome_representante_legal") }},
        {{ adapter.quote("qualificacao_representante_legal") }},
        {{ adapter.quote("faixa_etaria") }}

      from source
  )
  select * from renamed
    