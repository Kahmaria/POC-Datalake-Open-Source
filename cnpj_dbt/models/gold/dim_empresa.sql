select
    cnpj_basico,
    razao_social,
    natureza_juridica,
    porte_empresa,
    capital_social,
    ente_federativo_responsavel,
    data_inicio_atividade,
    situacao_cadastral,
    motivo as motivo_situacao,
    data_situacao_cadastral,
    current_date as data_carga
from {{ ref('int_empresa') }}