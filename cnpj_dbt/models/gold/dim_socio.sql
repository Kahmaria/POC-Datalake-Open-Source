select
    *,
    current_date as data_carga
from {{ ref('int_socio') }}