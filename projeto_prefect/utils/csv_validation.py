from pyspark.sql import DataFrame
from pyspark.sql.functions import col, size, split


def validate_csv_structure(
    df_raw: DataFrame,
    expected_columns: int,
    delimiter: str,
    base: str
) -> DataFrame:
    """
    Valida se as linhas possuem o número correto de colunas.
    Adiciona coluna com nome do arquivo de origem.
    """

    # Conta colunas por linha
    df_count = df_raw.withColumn(
        "column_count",
        size(split(col("value"), delimiter))
    )

    # Linhas válidas
    df_valid = df_count.filter(col("column_count") == expected_columns)

    # Linhas inválidas
    df_invalid = df_count.filter(col("column_count") != expected_columns)

    invalid_count = df_invalid.count()

    if invalid_count > 0:
        print(f"[WARNING] {invalid_count} linhas inválidas encontradas em {base}")
        df_invalid.select("value").show(5, truncate=False)

    # Retorna somente válidas
    return df_valid.drop("column_count")