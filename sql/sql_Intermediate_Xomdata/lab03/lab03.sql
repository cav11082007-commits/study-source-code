-- Bài 1.7
select c.category_name, p.product_name, p.price
from categories as c
    inner join product as p
    on p.category_id = c.caterory_id
where c.id is not NULL
order by c.category_name asc , p.price desc
