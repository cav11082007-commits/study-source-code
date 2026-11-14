-- Thực hành : Phân loại đơn hàng 
select id, total_amount, case 
when total_amount >= 30000000 then 'VIP'
when total_amount >= 10000000 then 'Large'
else 'Small'
end as category_label
from orders
order by total_amount desc


