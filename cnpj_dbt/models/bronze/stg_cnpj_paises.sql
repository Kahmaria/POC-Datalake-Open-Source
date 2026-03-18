
      select
         CAST(codigo_pais AS INT) AS id_pais,
         nome_pais as pais

      from {{ source('cnpj', 'paises') }}

    