CREATE DATABASE sales_intelligence_hub;
USE sales_intelligence_hub;

CREATE TABLE branches (
    branch_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_name VARCHAR(100) NOT NULL,
    branch_admin_name VARCHAR(100) NOT NULL
);

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('Super Admin', 'Admin') NOT NULL,
    branch_id INT NULL,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

CREATE TABLE customer_sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_id INT NOT NULL,
    customer_name VARCHAR(100) NOT NULL,
    mobile_number VARCHAR(15) NOT NULL UNIQUE,
    sale_date DATE NOT NULL,
    gross_sales DECIMAL(12,2) NOT NULL,
    received_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
    pending_amount DECIMAL(12,2) AS (gross_sales - received_amount) STORED,
    status ENUM('Open', 'Close') NOT NULL DEFAULT 'Open',
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

CREATE TABLE payment_splits (
    split_id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    amount_paid DECIMAL(12,2) NOT NULL,
    payment_method ENUM('Cash', 'UPI', 'Card') NOT NULL,
    payment_date DATE NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES customer_sales(sale_id)
);

DELIMITER $$

CREATE TRIGGER trg_update_received_amount
AFTER INSERT ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT SUM(amount_paid)
        FROM payment_splits
        WHERE sale_id = NEW.sale_id
    )
    WHERE sale_id = NEW.sale_id;
END$$

DELIMITER ;

INSERT INTO branches (branch_name, branch_admin_name) VALUES ('Chennai', 'Ravi Kumar');

INSERT INTO customer_sales (branch_id, customer_name, mobile_number, sale_date, gross_sales)
VALUES (1, 'Arun Test', '9000000001', '2026-08-01', 10000);

INSERT INTO payment_splits (sale_id, amount_paid, payment_method, payment_date)
VALUES (1, 4000, 'UPI', '2026-08-02');

SELECT * FROM customer_sales;  -- received_amount should now show 4000, pending_amount 6000

INSERT INTO branches (branch_name, branch_admin_name) VALUES
('Chennai', 'Ravi Kumar'),
('Delhi', 'Priya Singh'),
('Mumbai', 'Aditya Rao'),
('Bangalore', 'Sneha Iyer');

INSERT INTO customer_sales (branch_id, customer_name, mobile_number, sale_date, gross_sales) VALUES
(1, 'Customer A', '9000000002', '2026-07-05', 15000),
(2, 'Customer B', '9000000003', '2026-07-10', 22000),
(3, 'Customer C', '9000000004', '2026-07-15', 8000);
-- keep going with varied dates, branches, amounts

INSERT INTO payment_splits (sale_id, amount_paid, payment_method, payment_date) VALUES
(2, 10000, 'Cash', '2026-07-06'),
(2, 5000, 'UPI', '2026-07-20'),
(3, 22000, 'Card', '2026-07-11');
-- leave some sales fully unpaid, some partially, some fully paid — so status/pending queries have real variety

INSERT INTO users (full_name, email, password_hash, role, branch_id) VALUES
('Admin Super', 'super@company.com', 'PLACEHOLDER', 'Super Admin', NULL),
('Chennai Admin', 'chennai@company.com', 'PLACEHOLDER', 'Admin', 1);

SET SQL_SAFE_UPDATES = 0;
UPDATE customer_sales SET status = 'Close' WHERE pending_amount = 0;
SET SQL_SAFE_UPDATES = 1;

SELECT * FROM customer_sales;
SELECT * FROM branches;
SELECT * FROM payment_splits;
SELECT * FROM customer_sales WHERE status = 'Open';
SELECT cs.* FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id WHERE b.branch_name = 'Chennai';

SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales;
SELECT SUM(received_amount) AS total_received FROM customer_sales;
SELECT SUM(pending_amount) AS total_pending FROM customer_sales;
SELECT branch_id, COUNT(*) AS num_sales FROM customer_sales GROUP BY branch_id;
SELECT AVG(gross_sales) AS avg_sale FROM customer_sales;

SELECT cs.sale_id, cs.customer_name, b.branch_name
FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id;

SELECT cs.sale_id, cs.customer_name, SUM(ps.amount_paid) AS total_paid
FROM customer_sales cs LEFT JOIN payment_splits ps ON cs.sale_id = ps.sale_id
GROUP BY cs.sale_id, cs.customer_name;

SELECT b.branch_name, SUM(cs.gross_sales) AS branch_total
FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id
GROUP BY b.branch_name;

SELECT cs.sale_id, cs.customer_name, ps.payment_method
FROM customer_sales cs JOIN payment_splits ps ON cs.sale_id = ps.sale_id;

SELECT * FROM customer_sales WHERE pending_amount > 5000;

SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3;

SELECT b.branch_name, SUM(cs.gross_sales) AS total
FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id
GROUP BY b.branch_name ORDER BY total DESC LIMIT 1;

SELECT YEAR(sale_date) AS yr, MONTH(sale_date) AS mo, SUM(gross_sales) AS monthly_total
FROM customer_sales GROUP BY YEAR(sale_date), MONTH(sale_date);

SELECT ps.payment_method, SUM(ps.amount_paid) AS total_collected
FROM payment_splits ps GROUP BY ps.payment_method;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE payment_splits;
TRUNCATE TABLE customer_sales;
TRUNCATE TABLE users;
TRUNCATE TABLE branches;
SET FOREIGN_KEY_CHECKS = 1;

USE sales_intelligence_hub;
ALTER TABLE customer_sales ADD COLUMN product_name VARCHAR(50) AFTER mobile_number;

SELECT
  (SELECT COUNT(*) FROM branches) AS branches_count,
  (SELECT COUNT(*) FROM users) AS users_count,
  (SELECT COUNT(*) FROM customer_sales) AS sales_count,
  (SELECT COUNT(*) FROM payment_splits) AS splits_count;
  
  SELECT * FROM users;
  
  INSERT INTO users (user_id, full_name, email, password_hash, role, branch_id)
VALUES (1, 'superadmin', 'superadmin@company.com', 'super123', 'Super Admin', NULL);

SELECT * FROM users;

DELETE FROM customer_sales WHERE sale_id = 1001;
