
      select
          cast(codigo_cnae as int) as id_cnae,
          descricao_cnae
      from {{ source('cnpj', 'cnaes') }}