-- Tìm sản phẩm không có đánh giá nào bằng not exists
select p.product_name, p.price
from products p
where not exists ( select 1 from reviews r where p.id = r.product_id)
order by p.price desc