# Sales Intelligence Hub

A branch-based sales management system built with **MySQL, Python, and Streamlit**, featuring automated payment tracking via database triggers and a role-based admin dashboard.

## Problem Statement

Organizations operating across multiple branches often face challenges tracking sales, managing payment collections, monitoring pending amounts, and maintaining structured financial records. Manual tracking methods lead to data inconsistencies, duplicate entries, incorrect payment calculations, and lack of revenue transparency.

This system solves that by:
- Storing branch-wise sales records
- Automatically calculating net sales and pending amounts
- Supporting split payment tracking (multiple partial payments per sale)
- Automatically updating received/pending amounts using database triggers — no manual calculation ever required
- Providing an interactive Streamlit dashboard with role-based access for Super Admin and Admin users

## Database Design

Four relational tables in MySQL:

| Table | Purpose |
|---|---|
| `branches` | Stores branch details (name, admin) |
| `users` | Login accounts — Super Admin (all-branch access) or Admin (single-branch access) |
| `customer_sales` | Main financial table — one row per sale, with a generated `pending_amount` column |
| `payment_splits` | Multiple payment records per sale, supporting partial/split payments |

**Relationships:**
- `branches` → `users` and `customer_sales` (one branch has many users and sales)
- `customer_sales` → `payment_splits` (one sale can have many partial payments)

## Automation — The Trigger

An `AFTER INSERT` trigger on `payment_splits` automatically recalculates and updates `received_amount` in `customer_sales` every time a new payment is recorded:

```sql
CREATE TRIGGER trg_update_received_amount
AFTER INSERT ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT SUM(amount_paid) FROM payment_splits WHERE sale_id = NEW.sale_id
    )
    WHERE sale_id = NEW.sale_id;
END;
```

`pending_amount` is a **generated column** (`gross_sales - received_amount`), so it updates automatically the moment `received_amount` changes — no manual updates anywhere in the codebase.

## Dashboard Features

- Secure login with bcrypt-hashed passwords and session-based auth
- Role-based access control (Super Admin sees all branches; Admin sees only their own)
- Add new sales entries and record payment splits
- Live sales report with branch filtering
- Financial KPIs: Total Sales, Received, Pending, Pending Collection %
- Payment method breakdown (Cash / UPI / Card) as a bar chart
- Monthly sales trend line chart
- Predefined SQL report runner (Top sales, branch totals, pending >5000, etc.)

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up the database — run `sales_intelligent_hub.sql` in MySQL Workbench to create the schema and trigger, then import the dataset CSVs (branches, users, customer_sales, payment_splits) via the Table Data Import Wizard.
3. Update your MySQL password in `db_connection.py`.
4. Fix imported passwords into proper bcrypt hashes:
   ```bash
   python fix_imported_passwords.py
   ```
5. Launch the app:
   ```bash
   python -m streamlit run app.py
   ```

## Test Login Credentials

| Role | Branch | Email | Password |
|---|---|---|---|
| Super Admin | All branches | superadmin@company.com | super123 |
| Admin | Chennai | chennai@company.com | admin123 |
| Admin | Bangalore | bangalore@company.com | admin123 |
| Admin | Hyderabad | hyderabad@company.com | admin123 |
| Admin | Delhi | delhi@company.com | admin123 |
| Admin | Mumbai | mumbai@company.com | admin123 |
| Admin | Pune | pune@company.com | admin123 |
| Admin | Kolkata | kolkata@company.com | admin123 |
| Admin | Ahmedabad | ahmedabad@company.com | admin123 |

## SQL Queries

15 answered SQL questions (4 Basic, 4 Aggregation, 4 Join-based, 3 Financial Tracking) are documented in `sql_queries.sql`.

## Tech Stack

Python, MySQL, SQL Triggers, Generated Columns, Streamlit, bcrypt, pandas
