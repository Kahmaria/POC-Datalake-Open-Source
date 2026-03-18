select
    id_socio,
    cnpj_basico,
    tipo_socio,
    qualificacao,
    year(data_entrada_sociedade) as ano_entrada,
    month(data_entrada_sociedade) as mes_entrada
from {{ ref('int_socio') }}