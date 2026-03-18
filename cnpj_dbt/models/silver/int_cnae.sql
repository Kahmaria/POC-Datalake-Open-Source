
select
    id_cnae,
    descricao_cnae,
    substr(cast(id_cnae as varchar),1,1) as secao,
    substr(cast(id_cnae as varchar),1,2) as divisao,
    substr(cast(id_cnae as varchar),1,3) as grupo,
    substr(cast(id_cnae as varchar),1,4) as classe
from {{ ref('stg_cnpj_cnaes') }}