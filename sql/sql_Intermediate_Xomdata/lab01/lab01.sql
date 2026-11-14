-- JOIN Completed orders with customers
select o.id , c.full_name, c.city, o.total_amount, o.tatus
from customers as c
inner join orders as o
on o.customer_id = c.id
where status = 'Completed'
order by o.id asc
