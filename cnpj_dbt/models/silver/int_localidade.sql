
select
    id_municipio as codigo_municipio,
    municipio,
    'Brasil' as pais
from {{ ref('stg_cnpj_municipios') }}