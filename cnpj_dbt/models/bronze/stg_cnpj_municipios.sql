with source as (
        select * from {{ source('cnpj', 'municipios') }}
  ),
  renamed as (
      select
          {{ adapter.quote("codigo_municipio") }},
        {{ adapter.quote("nome_municipio") }}

      from source
  )
  select * from renamed
    