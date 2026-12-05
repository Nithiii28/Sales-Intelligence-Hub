-- Q1: Retrieve all records from the customer_sales table.
SELECT * FROM customer_sales;

-- Q2: Retrieve all records from the branches table.
SELECT * FROM branches;

-- Q4: Display all sales with status = 'Open'.
SELECT * FROM customer_sales WHERE status = 'Open';

-- Q5: Retrieve all sales belonging to the Chennai branch.
SELECT cs.* FROM customer_sales cs
JOIN branches b ON cs.branch_id = b.branch_id
WHERE b.branch_name = 'Chennai';

-- Q6: Calculate the total gross sales across all branches.
SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales;

-- Q7: Calculate the total received amount across all sales.
SELECT SUM(received_amount) AS total_received FROM customer_sales;

-- Q8: Calculate the total pending amount across all sales.
SELECT SUM(pending_amount) AS total_pending FROM customer_sales;

-- Q9: Count the total number of sales per branch.
SELECT branch_id, COUNT(*) AS num_sales FROM customer_sales GROUP BY branch_id;

-- Q11: Retrieve sales details along with the branch name.
SELECT cs.sale_id, cs.customer_name, b.branch_name
FROM customer_sales cs
JOIN branches b ON cs.branch_id = b.branch_id;

-- Q12: Retrieve sales details along with total payment received (using payment_splits).
SELECT cs.sale_id, cs.customer_name, SUM(ps.amount_paid) AS total_paid
FROM customer_sales cs
LEFT JOIN payment_splits ps ON cs.sale_id = ps.sale_id
GROUP BY cs.sale_id, cs.customer_name;

-- Q13: Show branch-wise total gross sales (using JOIN & GROUP BY).
SELECT b.branch_name, SUM(cs.gross_sales) AS branch_total
FROM customer_sales cs
JOIN branches b ON cs.branch_id = b.branch_id
GROUP BY b.branch_name;

-- Q14: Display sales along with payment method used.
SELECT cs.sale_id, cs.customer_name, ps.payment_method
FROM customer_sales cs
JOIN payment_splits ps ON cs.sale_id = ps.sale_id;

-- Q16: Find sales where the pending amount is greater than 5000.
SELECT * FROM customer_sales WHERE pending_amount > 5000;

-- Q17: Retrieve top 3 highest gross sales.
SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3;

-- Q20: Calculate payment method-wise total collection (Cash / UPI / Card).
SELECT payment_method, SUM(amount_paid) AS total_collected
FROM payment_splits
GROUP BY payment_method;
