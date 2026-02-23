with source as (
        select * from {{ source('cnpj', 'qualificacoes') }}
  ),
  renamed as (
      select
          {{ adapter.quote("codigo_qualificacao") }},
        {{ adapter.quote("descricao_qualificacao") }}

      from source
  )
  select * from renamed
    