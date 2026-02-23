with source as (
        select * from {{ source('cnpj', 'motivos') }}
  ),
  renamed as (
      select
          {{ adapter.quote("codigo_motivo") }},
        {{ adapter.quote("descricao_motivo") }}

      from source
  )
  select * from renamed
    