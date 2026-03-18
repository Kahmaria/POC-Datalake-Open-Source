SELECT
  cnpj_basico,
  cast(opcao_simples as BOOLEAN) as indicador_simples,
  CASE WHEN data_opcao_simples = '00000000' THEN null
    ELSE cast(date_parse(data_opcao_simples,'%Y%m%d') as date)
  END AS data_opcao_simples,
  CASE WHEN data_exclusao_simples = '00000000' THEN null
    ELSE cast(date_parse(data_exclusao_simples,'%Y%m%d') as date)
  END AS data_exclusao_simples,
  CAST(opcao_mei AS BOOLEAN) AS indicador_mei,
  CASE WHEN data_opcao_mei = '00000000' THEN null
    ELSE cast(date_parse(data_opcao_mei,'%Y%m%d') as date)
  END AS data_opcao_mei,
  CASE WHEN data_exclusao_mei = '00000000' THEN null
    ELSE cast(date_parse(data_exclusao_mei,'%Y%m%d') as date)
  END AS data_exclusao_mei
FROM {{ source('cnpj', 'simples') }}


    