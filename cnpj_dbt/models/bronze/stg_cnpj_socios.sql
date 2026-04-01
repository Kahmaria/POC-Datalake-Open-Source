
    SELECT
      cnpj_basico,
      identificador_socio,
      nome_socio_razao_social as nome_razao_social_socio,
      cpf_cnpj_socio,
      cast(qualificacao_socio as int) as qualificacao_socio,
      cast(date_parse(data_entrada_sociedade,'%Y%m%d') as date) as data_entrada_sociedade,
      cast(codigo_pais as int) as id_pais,
      cpf_representante_legal,
      nome_representante_legal,
      qualificacao_representante_legal,
      faixa_etaria
    FROM {{ source('cnpj', 'socios') }}
    LIMIT 100000
