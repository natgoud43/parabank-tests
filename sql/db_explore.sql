SELECT * FROM customer WHERE username = 'john';

SELECT * FROM ACCOUNT WHERE customer_id = 12212 AND balance > 1000 ORDER BY balance desc;

SELECT count(*) FROM "TRANSACTION";

SELECT * FROM "TRANSACTION" ORDER BY date DESC, id desc LIMIT 5;

SELECT c.username, c.first_name, c.last_name, a.id, a.balance, t.TYPE, t.amount, t.description, t.date
FROM customer c
JOIN ACCOUNT a ON c.id = a.customer_id
JOIN "TRANSACTION" t ON a.id = t.ACCOUNT_ID 
WHERE c.username = 'john' ORDER BY t.date DESC, t.id desc;