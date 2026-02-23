with source as (
        select * from {{ source('cnpj', 'empresas') }}
  )


SELECT
    cast(cnpj_basico as varchar) as cnpj_base,
    cast(razao_social as varchar) as razao_social,
    cast(natureza_juridica as integer) as natureza_juridica,
    cast(qualificacao_responsavel as integer) as qualificacao_responsavel,
    cast(cast(REPLACE(capital_social,',','.' ) as decimal(15,2)) as decimal(15,2)) as capital_social,
    cast(porte_empresa as integer) as porte_empresa,
    cast(ente_federativo_responsavel as varchar) as ente_federativo_responsavel
from source