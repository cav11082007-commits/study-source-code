select category_name, sum(ct.quantity*ct.unit_price) revenue
from order_details as ct
    inner join orders as d on ct.orders_id = orders.order_id
    inner join products as s on ct.products_id = s.product_id
    inner join categories as danhmuc    as s.catogories_id = danhmuc.categories_id
where orders.status = 'Completed'
group by category_name
order by revenue desc;

-- Đề tài
SELECT SUM(d.total_amount) AS revenue
FROM orders d
    INNER JOIN order_details ct ON ct.order_id = d.id;
-- Cách làm sai 
-- Giải quyết 
SELECT COUNT(d.id) AS wrong, COUNT(DISTINCT d.id) AS correct
FROM orders d
    INNER JOIN order_details ct ON ct.order_id = d.id; 

