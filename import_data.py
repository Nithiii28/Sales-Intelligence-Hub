import csv
import getpass
import bcrypt
import mysql.connector

password = getpass.getpass("MySQL root password: ")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=password,
    database="sales_intelligence_hub",
)
cur = conn.cursor()

def read(name):
    with open(name, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def none_if_blank(v):
    v = (v or "").strip()
    return v if v else None

# Clear old data so the script can be re-run safely
cur.execute("SET FOREIGN_KEY_CHECKS = 0")
for t in ["payment_splits", "customer_sales", "users", "branches"]:
    cur.execute(f"TRUNCATE TABLE {t}")
cur.execute("SET FOREIGN_KEY_CHECKS = 1")

# 1. branches
cur.executemany(
    "INSERT INTO branches (branch_id, branch_name, branch_admin_name) VALUES (%s, %s, %s)",
    [(r["branch_id"], r["branch_name"], r["branch_admin_name"]) for r in read("branches.csv")],
)

# 2. users (passwords hashed here)
rows = []
for r in read("users.csv"):
    hashed = bcrypt.hashpw(r["password"].encode(), bcrypt.gensalt()).decode()
    rows.append((r["user_id"], r["username"], r["email"], hashed, r["role"], none_if_blank(r["branch_id"])))
cur.executemany(
    "INSERT INTO users (user_id, full_name, email, password_hash, role, branch_id) VALUES (%s, %s, %s, %s, %s, %s)",
    rows,
)

# 3. customer_sales
cur.executemany(
    """INSERT INTO customer_sales
       (sale_id, branch_id, customer_name, mobile_number, product_name,
        sale_date, gross_sales, received_amount, status)
       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
    [(r["sale_id"], r["branch_id"], r["name"], r["mobile_number"], r["product_name"],
      r["date"], r["gross_sales"], r["received_amount"], r["status"]) for r in read("customer_sales.csv")],
)

# 4. payment_splits (the trigger updates received_amount)
cur.executemany(
    """INSERT INTO payment_splits (split_id, sale_id, amount_paid, payment_method, payment_date)
       VALUES (%s, %s, %s, %s, %s)""",
    [(r["payment_id"], r["sale_id"], r["amount_paid"], r["payment_method"], r["payment_date"])
     for r in read("payment_splits.csv")],
)

conn.commit()

for t in ["branches", "users", "customer_sales", "payment_splits"]:
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    print(t, cur.fetchone()[0])

cur.close()
conn.close()
print("Import done.")