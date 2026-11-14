-- Phân loại khách hàng theo tổng chi tiêu từ các đơn hoàn tất
-- Phân hạng khách hàng theo tổng chi tiêu từ các đơn hoàn tất.
-- Yêu cầu
-- Cột trả về: full_name, total_spent, customer_tier
-- total_spent: tổng số tiền khách đã chi qua các đơn đã hoàn tất
-- Chỉ tính các đơn có status = 'Completed', ghép mỗi đơn về đúng khách hàng của đơn đó
-- Phân hạng khách (customer_tier) theo tổng chi tiêu, xét lần lượt:
-- Tổng chi tiêu ≥ 50000000 → 'VIP'
-- Tổng chi tiêu ≥ 20000000 → 'Loyal'
-- Còn lại → 'Regular'
-- Kết quả gom về mỗi khách một dòng
-- Sắp xếp: theo total_spent giảm dần
-- Edge case: khách không có đơn Completed nào sẽ không xuất hiện trong kết quả
SELECT   c.full_name,
         sum(o.total_amount) AS total_spent,
         CASE WHEN sum(o.total_amount) >= 50000000 THEN 'VIP' WHEN sum(o.total_amount) >= 20000000 THEN 'Loyal' ELSE 'Regular' END AS customer_tier
FROM     customers AS c
         INNER JOIN
         orders AS o
         ON c.id = o.customer_id
WHERE    o.status = 'Completed'
GROUP BY c.id
ORDER BY total_spent DESC;