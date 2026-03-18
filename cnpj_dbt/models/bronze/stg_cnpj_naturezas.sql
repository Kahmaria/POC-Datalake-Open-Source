
      select
        CAST(codigo_natureza_juridica AS INT) AS id_natureza_juridica,
        descricao_natureza_juridica AS natureza_juridica

      from {{ source('cnpj', 'naturezas') }}

    