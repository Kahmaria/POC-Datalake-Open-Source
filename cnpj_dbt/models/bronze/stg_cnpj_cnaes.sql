with source as (
        select * from {{ source('cnpj', 'cnaes') }}
  )

      select
          cast(codigo_cnae as int) as id_cnae,
          descricao_cnae
      from source