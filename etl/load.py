from google.cloud import bigquery
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.setting import PROJECT_ID, DEST_DATASET


def create_dataset_if_not_exists(client: bigquery.Client) -> None:
    """
    Crea el dataset destino en BigQuery si no existe.

    Args:
        client: Cliente autenticado de BigQuery.
    """
    dataset_ref = f"{PROJECT_ID}.{DEST_DATASET}"
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US"

    client.create_dataset(dataset, exists_ok=True)
    print(f"[load] Dataset listo: {dataset_ref}")


def load_table(client: bigquery.Client, df: pd.DataFrame, table_name: str) -> None:
    """
    Carga un DataFrame como tabla en BigQuery.

    Args:
        client: Cliente autenticado de BigQuery.
        df: DataFrame a cargar.
        table_name: Nombre de la tabla destino.
    """
    table_ref = f"{PROJECT_ID}.{DEST_DATASET}.{table_name}"

    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        autodetect=True
    )

    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()

    print(f"[load] {table_name}: {len(df)} filas cargadas en {table_ref}")


def load_all(data: dict) -> None:
    """
    Carga todos los DataFrames transformados en BigQuery.

    Args:
        data: Diccionario con DataFrames listos de transform_all().
    """
    client = bigquery.Client(project=PROJECT_ID)

    create_dataset_if_not_exists(client)

    for table_name, df in data.items():
        load_table(client, df, table_name)

    print("[load] ETL completado exitosamente")