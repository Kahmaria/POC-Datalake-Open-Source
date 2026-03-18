
      select
         CAST(codigo_municipio AS INT) AS id_municipio,
         nome_municipio AS municipio

      from {{ source('cnpj', 'municipios') }}
  
    