with source as (
        select * from {{ source('cnpj', 'naturezas') }}
  ),
  renamed as (
      select
          {{ adapter.quote("codigo_natureza_juridica") }},
        {{ adapter.quote("descricao_natureza_juridica") }}

      from source
  )
  select * from renamed
    