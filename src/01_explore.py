import pandas as pd

SID = 2026201118
ORDERS_PATH = f"data/orders_{SID}.csv"
CUSTOMERS_PATH = f"data/customers_{SID}.jsonl"

df_ord = pd.read_csv(ORDERS_PATH, na_values=["N/A"])
df_cust = pd.read_json(CUSTOMERS_PATH, lines=True)

print("=== ORDERS: shape ===")
print(df_ord.shape)
print("\n=== ORDERS: info() ===")
df_ord.info()
print("\n=== ORDERS: isna().sum() ===")
print(df_ord.isna().sum())
print("\n=== ORDERS: status value_counts() ===")
print(df_ord["status"].value_counts(dropna=False))
print("\n=== ORDERS: sample(15, random_state=1) ===")
print(df_ord.sample(15, random_state=1))
print("\n=== ORDERS: describe(include='all') ===")
print(df_ord.describe(include="all"))

print("\n" + "=" * 50)
print("=== CUSTOMERS: shape ===")
print(df_cust.shape)
print("\n=== CUSTOMERS: info() ===")
df_cust.info()
print("\n=== CUSTOMERS: isna().sum() ===")
print(df_cust.isna().sum())
print("\n=== CUSTOMERS: city value_counts() ===")
print(df_cust["city"].value_counts(dropna=False))
print("\n=== CUSTOMERS: sample(15, random_state=1) ===")
print(df_cust.sample(15, random_state=1))
