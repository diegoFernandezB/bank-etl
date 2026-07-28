from google.cloud import bigquery
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.setting import PROJECT_ID, SOURCE_DATASET, SOURCE_TABLES


def get_client() -> bigquery.Client:
    """Crea y retorna un cliente autenticado de BigQuery."""
    return bigquery.Client(project=PROJECT_ID)


def extract_table(table_name: str) -> pd.DataFrame:
    """
    Extrae una tabla completa desde el dataset de datos crudos.

    Args:
        table_name: Nombre de la tabla a extraer.

    Returns:
        DataFrame con los datos de la tabla.
    """
    client = get_client()
    query = f"SELECT * FROM `{PROJECT_ID}.{SOURCE_DATASET}.{table_name}`"

    print(f"[extract] Leyendo tabla: {table_name}")
    df = client.query(query).to_dataframe()
    print(f"[extract] {table_name}: {len(df)} filas extraídas")

    return df


def extract_all() -> dict:
    """
    Extrae las 3 tablas fuente definidas en settings.py.

    Returns:
        Diccionario con nombre de tabla como clave y DataFrame como valor.
    """
    return {table: extract_table(table) for table in SOURCE_TABLES}