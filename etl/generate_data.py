from faker import Faker
import random
import pandas as pd

fake = Faker()

n_holder = 1000
n_banks = 10

CITIES = ["Santiago", "Valparaíso", "Concepción", "La Serena",
    "Antofagasta", "Temuco", "Rancagua", "Talca"]

def generate_banks() -> pd.DataFrame:
    """genera catalogo de sucursales"""
    banks = []
    for i in range(1, n_banks + 1):
        banks.append({
            "bank_id": i,
            "bank_name": f"Sucursal {fake.city()}",
            "city": random.choice(CITIES)
        })
    return pd.DataFrame(banks)

def generate_holders() -> pd.DataFrame:
    """
    Genera los clientes con sus factores de riesgo crudos.
    El risk_score se calculará después, en transform.py.
    """
    holders = []
    for i in range(1, n_holder + 1):
        currently_in_default = random.choices([True, False], weights=[15, 85])[0]
        historical_default_count = random.randint(0, 5)
        late_payments_count = random.randint(0, 20)
        on_time_payments_count = random.randint(10, 100)

        holders.append({
            "holder_id": i,
            "name": fake.name(),
            "city": random.choice(CITIES),
            "account_balance": round(random.uniform(50000, 5000000)),
            "loan_amount_requested": round(random.uniform(0, 10000000)),
            "on_time_payments_count": on_time_payments_count,
            "late_payments_count": late_payments_count,
            "currently_in_default": currently_in_default,
            "historical_default_count": historical_default_count
        })

    return pd.DataFrame(holders)


TRANSACTION_TYPES = ["Depósito", "Retiro", "Transferencia", "Pago"]
PAYMENT_CHANNELS = ["Tienda física", "Web", "App móvil", "Cajero automático"]

def generate_transactions(holders_df: pd.DataFrame, banks_df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera transacciones para cada holder, entre 150 y 250 por año.
    Cada transacción está asociada a un holder y un banco existentes.
    """
    transactions = []
    transaction_id = 1

    for holder_id in holders_df["holder_id"]:
        n_transactions = random.randint(150, 250)

        for _ in range(n_transactions):
            transactions.append({
                "transaction_id": transaction_id,
                "holder_id": holder_id,
                "bank_id": random.choice(banks_df["bank_id"].tolist()),
                "transaction_date": fake.date_between(start_date="-1y", end_date="today"),
                "transaction_type": random.choice(TRANSACTION_TYPES),
                "payment_channel": random.choice(PAYMENT_CHANNELS),
                "amount": round(random.uniform(1000, 500000))
            })
            transaction_id += 1

    return pd.DataFrame(transactions)

if __name__ == "__main__":
    banks_df = generate_banks()
    holders_df = generate_holders()
    transactions_df = generate_transactions(holders_df, banks_df)

    banks_df.to_csv("data/banks.csv", index=False)
    holders_df.to_csv("data/holders.csv", index=False)
    transactions_df.to_csv("data/transactions.csv", index=False)

    print(f"[generate] banks: {len(banks_df)} filas")
    print(f"[generate] holders: {len(holders_df)} filas")
    print(f"[generate] transactions: {len(transactions_df)} filas")
    
    