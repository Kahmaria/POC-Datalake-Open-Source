with source as (
        select * from {{ source('cnpj', 'paises') }}
  ),
  renamed as (
      select
          {{ adapter.quote("codigo_pais") }},
        {{ adapter.quote("nome_pais") }}

      from source
  )
  select * from renamed
    