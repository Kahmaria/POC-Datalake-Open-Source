with source as (
        select * from {{ source('cnpj', 'simples') }}
  ),
  renamed as (
      select
          {{ adapter.quote("cnpj_basico") }},
        {{ adapter.quote("opcao_simples") }},
        {{ adapter.quote("data_opcao_simples") }},
        {{ adapter.quote("data_exclusao_simples") }},
        {{ adapter.quote("opcao_mei") }},
        {{ adapter.quote("data_opcao_mei") }},
        {{ adapter.quote("data_exclusao_mei") }}

      from source
  )
  select * from renamed
    