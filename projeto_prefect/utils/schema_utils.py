import yaml
from pyspark.sql.types import *

TYPE_MAPPING = {
    "string": StringType(),
    "int": IntegerType(),
    "long": LongType(),
    "double": DoubleType()
}

def load_spark_schema(schema_path: str, base: str):
    with open(schema_path, "r", encoding="utf-8") as f:
        schemas = yaml.safe_load(f)

    if base not in schemas:
        raise ValueError(f"Schema não encontrado para base '{base}'")

    fields = [
        StructField(col["name"], TYPE_MAPPING[col["type"]], True)
        for col in schemas[base]["columns"]
    ]

    return StructType(fields), schemas[base].get("delimiter", ";")