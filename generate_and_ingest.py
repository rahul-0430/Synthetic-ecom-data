import sqlite3
import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()

# ============================================================
# 1) GENERATE SYNTHETIC DATA
# ============================================================

# ---- Customers ----
customers = []
for i in range(1, 101):
    customers.append({
        "customer_id": f"C{i:03}",
        "name": fake.name(),
        "email": fake.email(),
        "city": fake.city(),
        "signup_date": fake.date_between(start_date='-2y', end_date='today')
    })

df_customers = pd.DataFrame(customers)
df_customers.to_csv("customers.csv", index=False)

# ---- Products ----
categories = ["Electronics", "Footwear", "Clothing", "Kitchen", "Sports"]

products = []
for i in range(1, 51):
    products.append({
        "product_id": f"P{i:03}",
        "product_name": fake.word().capitalize(),
        "category": random.choice(categories),
        "price": random.randint(100, 5000),
        "stock": random.randint(10, 300)
    })

df_products = pd.DataFrame(products)
df_products.to_csv("products.csv", index=False)

# ---- Orders ----
orders = []
for i in range(1, 501):
    orders.append({
        "order_id": f"O{i:04}",
        "customer_id": random.choice(df_customers["customer_id"]),
        "order_date": fake.date_between(start_date='-1y', end_date='today'),
        "status": random.choice(["Delivered", "Shipped", "Cancelled"]),
        "total_amount": 0  # will update later
    })

df_orders = pd.DataFrame(orders)

# ---- Order Items ----
order_items = []
for order in df_orders["order_id"]:
    num_items = random.randint(1, 5)
    for _ in range(num_items):
        product = df_products.sample(1).iloc[0]
        order_items.append({
            "order_item_id": fake.uuid4(),
            "order_id": order,
            "product_id": product["product_id"],
            "quantity": random.randint(1, 3),
            "price": product["price"]
        })

df_order_items = pd.DataFrame(order_items)
df_order_items.to_csv("order_items.csv", index=False)

# Update total_amount
order_totals = df_order_items.groupby("order_id")["price"].sum()
df_orders["total_amount"] = df_orders["order_id"].map(order_totals).fillna(0)
df_orders.to_csv("orders.csv", index=False)

# ---- Payments ----
payments = []
for order in df_orders.itertuples():
    if order.status != "Cancelled":
        payments.append({
            "payment_id": f"PM{random.randint(1000,9999)}",
            "order_id": order.order_id,
            "amount": order.total_amount,
            "payment_method": random.choice(["UPI", "Card", "NetBanking", "Wallet"]),
            "payment_date": order.order_date
        })

df_payments = pd.DataFrame(payments)
df_payments.to_csv("payments.csv", index=False)

# ============================================================
# 2) LOAD INTO SQLITE DATABASE
# ============================================================

conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

# ---- Create Tables ----
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT,
    city TEXT,
    signup_date TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price INTEGER,
    stock INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT,
    order_date TEXT,
    status TEXT,
    total_amount REAL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id TEXT,
    product_id TEXT,
    quantity INTEGER,
    price REAL,
    FOREIGN KEY(order_id) REFERENCES orders(order_id),
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS payments (
    payment_id TEXT PRIMARY KEY,
    order_id TEXT,
    amount REAL,
    payment_method TEXT,
    payment_date TEXT,
    FOREIGN KEY(order_id) REFERENCES orders(order_id)
)
""")

# ---- Ingest Data into SQLite ----
df_customers.to_sql("customers", conn, if_exists="append", index=False)
df_products.to_sql("products", conn, if_exists="append", index=False)
df_orders.to_sql("orders", conn, if_exists="append", index=False)
df_order_items.to_sql("order_items", conn, if_exists="append", index=False)
df_payments.to_sql("payments", conn, if_exists="append", index=False)

conn.commit()
conn.close()

print("Data generated and inserted into ecommerce.db successfully!")
