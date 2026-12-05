SELECT device_id, STRING_AGG(DISTINCT customer, ',') AS customers
FROM 'data/transactions.csv' 
GROUP BY device_id
HAVING COUNT(DISTINCT customer) > 1