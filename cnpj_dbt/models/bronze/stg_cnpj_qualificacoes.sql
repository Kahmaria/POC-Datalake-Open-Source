
      select
        CAST(codigo_qualificacao AS INT) AS id_qualificacao,
        descricao_qualificacao AS qualificacao

      from {{ source('cnpj', 'qualificacoes') }}

