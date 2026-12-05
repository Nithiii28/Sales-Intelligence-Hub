import streamlit as st
import bcrypt
from db_connection import run_query

st.set_page_config(page_title="Sales Intelligence Hub", layout="wide")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login(email, password):
    users = run_query("SELECT * FROM users WHERE email=%s", (email,))
    if users and bcrypt.checkpw(password.encode(), users[0]["password_hash"].encode()):
        st.session_state.logged_in = True
        st.session_state.user = users[0]
        return True
    return False

if not st.session_state.logged_in:
    st.title("Login — Sales Intelligence Hub")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if login(email, password):
            st.rerun()
        else:
            st.error("Invalid email or password")
    st.stop()

user = st.session_state.user
st.sidebar.write(f"Logged in as: {user['full_name']} ({user['role']})")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

def is_super_admin():
    return user["role"] == "Super Admin"

def visible_branch_filter():
    if is_super_admin():
        return "", ()
    return "WHERE branch_id=%s", (user["branch_id"],)

st.title("Sales Intelligence Hub")

# ---------- Add New Sale ----------
st.header("Add New Sale")
branches = run_query("SELECT * FROM branches")
branch_names = {b["branch_name"]: b["branch_id"] for b in branches}

if is_super_admin():
    chosen_branch = st.selectbox("Branch", list(branch_names.keys()))
    branch_id = branch_names[chosen_branch]
else:
    branch_id = user["branch_id"]
    st.write(f"Branch ID: {user['branch_id']}")

with st.form("add_sale_form"):
    customer_name = st.text_input("Customer Name")
    mobile = st.text_input("Mobile Number")
    product_name = st.text_input("Product Name")
    sale_date = st.date_input("Sale Date")
    gross_sales = st.number_input("Gross Sales Amount", min_value=0.0)
    submitted = st.form_submit_button("Add Sale")
    if submitted:
        run_query(
            "INSERT INTO customer_sales (branch_id, customer_name, mobile_number, product_name, sale_date, gross_sales) VALUES (%s,%s,%s,%s,%s,%s)",
            (branch_id, customer_name, mobile, product_name, sale_date, gross_sales), fetch=False
        )
        st.success("Sale added!")
        st.rerun()

# ---------- Add Payment Split ----------
st.header("Add Payment Split")
where_clause, params = visible_branch_filter()
sales = run_query(f"SELECT sale_id, customer_name FROM customer_sales {where_clause}", params)
sale_options = {f"{s['sale_id']} - {s['customer_name']}": s["sale_id"] for s in sales}

if sale_options:
    with st.form("add_payment_form"):
        chosen_sale = st.selectbox("Sale", list(sale_options.keys()))
        amount_paid = st.number_input("Amount Paid", min_value=0.0)
        payment_method = st.selectbox("Payment Method", ["Cash", "UPI", "Card"])
        payment_date = st.date_input("Payment Date")
        submitted2 = st.form_submit_button("Add Payment")
        if submitted2:
            run_query(
                "INSERT INTO payment_splits (sale_id, amount_paid, payment_method, payment_date) VALUES (%s,%s,%s,%s)",
                (sale_options[chosen_sale], amount_paid, payment_method, payment_date), fetch=False
            )
            st.success("Payment recorded — received/pending amounts auto-updated by trigger.")
            st.rerun()
else:
    st.info("No sales available yet to add a payment for.")

# ---------- Sales Report + KPIs ----------
st.header("Sales Report")
import pandas as pd
data = run_query(f"SELECT * FROM customer_sales {where_clause}", params)
df = pd.DataFrame(data)

if is_super_admin() and not df.empty:
    branch_filter = st.selectbox("Filter by Branch (optional)", ["All"] + list(branch_names.keys()))
    if branch_filter != "All":
        df = df[df["branch_id"] == branch_names[branch_filter]]

if not df.empty:
    df["sale_date"] = pd.to_datetime(df["sale_date"])

    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        start_date = st.date_input("Start Date", value=df["sale_date"].min().date())
    with fcol2:
        end_date = st.date_input("End Date", value=df["sale_date"].max().date())
    with fcol3:
        product_options = ["All"] + sorted(df["product_name"].dropna().unique().tolist())
        product_filter = st.selectbox("Filter by Product", product_options)

    df = df[(df["sale_date"] >= pd.to_datetime(start_date)) & (df["sale_date"] <= pd.to_datetime(end_date))]
    if product_filter != "All":
        df = df[df["product_name"] == product_filter]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Sales", f"₹{df['gross_sales'].sum():,.0f}")
    col2.metric("Received", f"₹{df['received_amount'].sum():,.0f}")
    col3.metric("Pending", f"₹{df['pending_amount'].sum():,.0f}")
    st.dataframe(df, hide_index=True)

    if df['gross_sales'].sum() > 0:
        pending_pct = (df['pending_amount'].sum() / df['gross_sales'].sum()) * 100
        st.metric("Pending Collection %", f"{pending_pct:.1f}%")

    monthly = df.groupby(df['sale_date'].dt.to_period('M'))['gross_sales'].sum().astype(float)
    monthly.index = monthly.index.astype(str)
    st.subheader("Sales Trend Over Time")
    st.line_chart(monthly)
else:
    st.info("No records found.")

    # ---------- Payment Method Summary ----------
st.header("Payment Method Summary")
pm_query = "SELECT payment_method, SUM(amount_paid) AS total FROM payment_splits ps JOIN customer_sales cs ON ps.sale_id = cs.sale_id"
if where_clause:
    pm_query += " " + where_clause.replace("WHERE branch_id", "WHERE cs.branch_id")
pm_query += " GROUP BY payment_method"
pm_data = run_query(pm_query, params)

if pm_data:
    pm_df = pd.DataFrame(pm_data)
    pm_df["total"] = pm_df["total"].astype(float)
    pm_df = pm_df.set_index("payment_method")
    st.bar_chart(pm_df)

else:
    st.info("No payments recorded yet.")

# ---------- Predefined Queries ----------
st.header("Run Predefined Query")
predefined = {
    "All customer_sales records": "SELECT * FROM customer_sales",
    "All branches records": "SELECT * FROM branches",
    "All payment_splits records": "SELECT * FROM payment_splits",
    "Sales with status Open": "SELECT * FROM customer_sales WHERE status = 'Open'",
    "Sales in Chennai branch": "SELECT cs.* FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id WHERE b.branch_name = 'Chennai'",
    "Total gross sales (all branches)": "SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales",
    "Total received amount": "SELECT SUM(received_amount) AS total_received FROM customer_sales",
    "Total pending amount": "SELECT SUM(pending_amount) AS total_pending FROM customer_sales",
    "Sales count per branch": "SELECT branch_id, COUNT(*) AS num_sales FROM customer_sales GROUP BY branch_id",
    "Average gross sales amount": "SELECT AVG(gross_sales) AS avg_gross_sales FROM customer_sales",
    "Sales with branch name": "SELECT cs.sale_id, cs.customer_name, b.branch_name FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id",
    "Sales with total payment received": "SELECT cs.sale_id, cs.customer_name, SUM(ps.amount_paid) AS total_paid FROM customer_sales cs LEFT JOIN payment_splits ps ON cs.sale_id = ps.sale_id GROUP BY cs.sale_id, cs.customer_name",
    "Branch-wise total gross sales": "SELECT b.branch_name, SUM(cs.gross_sales) AS branch_total FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id GROUP BY b.branch_name",
    "Sales with payment method": "SELECT cs.sale_id, cs.customer_name, ps.payment_method FROM customer_sales cs JOIN payment_splits ps ON cs.sale_id = ps.sale_id",
    "Sales with branch admin name": "SELECT cs.sale_id, cs.customer_name, b.branch_admin_name FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id",
    "Pending amount > 5000": "SELECT * FROM customer_sales WHERE pending_amount > 5000",
    "Top 3 highest gross sales": "SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3",
    "Branch with highest total gross sales": "SELECT b.branch_name, SUM(cs.gross_sales) AS total FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id GROUP BY b.branch_name ORDER BY total DESC LIMIT 1",
    "Monthly sales summary": "SELECT YEAR(sale_date) AS yr, MONTH(sale_date) AS mo, SUM(gross_sales) AS monthly_total FROM customer_sales GROUP BY YEAR(sale_date), MONTH(sale_date)",
    "Payment method-wise total collection": "SELECT payment_method, SUM(amount_paid) AS total_collected FROM payment_splits GROUP BY payment_method",
}
choice = st.selectbox("Choose a report", list(predefined.keys()))
if st.button("Run Query"):
    result = run_query(predefined[choice])
    st.dataframe(pd.DataFrame(result), hide_index=True)