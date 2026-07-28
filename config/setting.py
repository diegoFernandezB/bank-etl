import os

# Proyecto GCP
PROJECT_ID = os.getenv("GCP_PROJECT_ID", "banking-etl")

# Dataset origen y destino (mismo dataset, datos ya están en BigQuery)
SOURCE_DATASET = "bank_analytics"
DEST_DATASET = "bank_analytics_processed"

# Tablas de origen (datos crudos ya cargados)
SOURCE_TABLES = [
    "holders",
    "banks",
    "transactions",
]

# Pesos para el cálculo de risk_score
RISK_WEIGHTS = {
    "currently_in_default": 0.35,
    "historical_default_count": 0.25,
    "late_payments_count": 0.20,
    "loan_amount_requested": 0.12,
    "account_balance": 0.08,
}