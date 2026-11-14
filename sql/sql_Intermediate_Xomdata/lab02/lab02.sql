-- In ra khách hàng chưa mua hàng 
select c.full_name, c.email, c.city
from customers as c 
left join orders as o 
on orders.customer_id = c.id
where o.id is NULL
