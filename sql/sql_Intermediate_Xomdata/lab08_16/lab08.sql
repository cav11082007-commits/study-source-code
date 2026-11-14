select strftime('%Y-%m',payment_date) as month , 
method, 
sum(amout) as total_amount, 
count(*) as num_transactions  -- Xử lí in ra 4 dòng chứ không phải 1 
from payments
where status = 'Success'
group by month, method
order by month asc, total_amount desc