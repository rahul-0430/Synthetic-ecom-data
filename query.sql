SELECT 
    o.order_id,
    o.order_date,
    o.status,
    c.customer_id,
    c.name AS customer_name,
    c.email,
    c.city,
    p.product_id,
    p.product_name,
    p.category,
    oi.quantity,
    oi.price AS item_price,
    (oi.quantity * oi.price) AS line_total,
    pay.amount AS payment_amount,
    pay.payment_method,
    pay.payment_date
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN payments pay ON o.order_id = pay.order_id
ORDER BY o.order_date DESC;
