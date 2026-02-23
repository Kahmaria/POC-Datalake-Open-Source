with source as (
        select * from {{ source('cnpj', 'cnaes') }}
  ),
  renamed as (
      select
          

      from source
  )
  select * from renamed
    