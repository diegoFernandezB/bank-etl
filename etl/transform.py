import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.setting import RISK_WEIGHTS


def calculate_risk_score(holders: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el risk_score de cada holder a partir de sus factores crudos
    Args:
        holders: DataFrame crudo de la tabla holders.

    Returns:
        DataFrame con la columna risk_score agregada.
    """
    df = holders.copy()

    # Normaliz cada factor a una escala 0-1 antes de ponderar
    default_norm = df["currently_in_default"].astype(int)
    historical_norm = df["historical_default_count"] / df["historical_default_count"].max()
    late_norm = df["late_payments_count"] / df["late_payments_count"].max()
    loan_norm = df["loan_amount_requested"] / df["loan_amount_requested"].max()
    balance_norm = df["account_balance"] / df["account_balance"].max()

    df["risk_score"] = (
        default_norm * RISK_WEIGHTS["currently_in_default"] +
        historical_norm * RISK_WEIGHTS["historical_default_count"] +
        late_norm * RISK_WEIGHTS["late_payments_count"] +
        loan_norm * RISK_WEIGHTS["loan_amount_requested"] +
        (1 - balance_norm) * RISK_WEIGHTS["account_balance"]
    )

    df["risk_score"] = (df["risk_score"] * 100).round(2)

    return df

def calculate_risk_by_city(holders: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el riesgo promedio por ciudad.

    Args:
        holders: DataFrame de holders con risk_score ya calculado.

    Returns:
        DataFrame con riesgo promedio y cantidad de clientes por ciudad.
    """
    result = holders.groupby("city").agg(
        avg_risk_score=("risk_score", "mean"),
        customer_count=("holder_id", "count")
    ).reset_index()

    result["avg_risk_score"] = result["avg_risk_score"].round(2)

    return result.sort_values("avg_risk_score", ascending=False)

def calculate_vip_customers(holders: pd.DataFrame, threshold: float = 3000000) -> pd.DataFrame:
    """
    FIltra los clientes VIP según un umbral fijo de balance.

    Args:
        holders: DataFrame de holders.
        threshold: Monto mínimo de balance para considerar VIP.

    Returns:
        DataFrame con solo los clientes que califican como VIP.
    """
    vip = holders[holders["account_balance"] >= threshold]

    return vip[["holder_id", "name", "city", "account_balance"]].sort_values(
        "account_balance", ascending=False
    )
    
def calculate_top_transacting_customers(transactions: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula los clientes con más transacciones y mayor monto movido.

    Args:
        transactions: DataFrame de transacciones.

    Returns:
        DataFrame con conteo, monto total y rango de fechas por cliente.
    """
    result = transactions.groupby("holder_id").agg(
        transaction_count=("transaction_id", "count"),
        total_amount=("amount", "sum"),
        first_transaction_date=("transaction_date", "min"),
        last_transaction_date=("transaction_date", "max")
    ).reset_index()

    return result.sort_values("transaction_count", ascending=False)

def calculate_customers_by_city(holders: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula cantidad de clientes por ciudad.

    Args:
        holders: DataFrame de holders.

    Returns:
        DataFrame con conteo de clientes por ciudad.
    """
    result = holders.groupby("city").agg(
        customer_count=("holder_id", "count")
    ).reset_index()

    return result.sort_values("customer_count", ascending=False)

def calculate_payment_channel_usage(transactions: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula uso de cada canal de pago.

    Args:
        transactions: DataFrame de transacciones.

    Returns:
        DataFrame con conteo y monto total por canal de pago.
    """
    result = transactions.groupby("payment_channel").agg(
        transaction_count=("transaction_id", "count"),
        total_amount=("amount", "sum")
    ).reset_index()

    return result.sort_values("transaction_count", ascending=False)

def transform_all(data: dict) -> dict:
    """
    Ejecuta todas las transformaciones sobre los datos extraídos.

    Args:
        data: Diccionario con DataFrames crudos de extract_all().

    Returns:
        Diccionario con DataFrames transformados listos para cargar.
    """
    holders_with_risk = calculate_risk_score(data["holders"])

    return {
        "holders": holders_with_risk,
        "banks": data["banks"],
        "transactions": data["transactions"],
        "risk_by_city": calculate_risk_by_city(holders_with_risk),
        "vip_customers": calculate_vip_customers(holders_with_risk),
        "top_transacting_customers": calculate_top_transacting_customers(data["transactions"]),
        "customers_by_city": calculate_customers_by_city(holders_with_risk),
        "payment_channel_usage": calculate_payment_channel_usage(data["transactions"])
    }
    
    