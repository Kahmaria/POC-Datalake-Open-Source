
      select
        CAST(codigo_motivo AS INT) as id_motivo,
        descricao_motivo AS motivo

      from {{ source('cnpj', 'motivos') }}

    