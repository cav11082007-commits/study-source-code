-- Xây dựng báo cáo doanh thu theo danh mục sản phẩm, chỉ tính các đơn hoàn tất.
-- Yêu cầu
-- Cột trả về: category_name, products_sold, total_revenue, avg_revenue
-- Kết hợp thông tin từ chi tiết đơn hàng, sản phẩm, danh mục và đơn hàng để có đủ dữ liệu báo cáo
-- Chỉ tính các dòng thuộc đơn có status = 'Completed'
-- products_sold: tổng số lượng sản phẩm đã bán trong danh mục
-- total_revenue: tổng doanh thu của danh mục (mỗi dòng chi tiết đóng góp số lượng nhân đơn giá)
-- avg_revenue: doanh thu trung bình trên mỗi dòng chi tiết đơn hàng của danh mục - giữ nguyên giá trị, không làm tròn
-- Gom nhóm theo danh mục, sắp xếp theo tổng doanh thu giảm dần
SELECT   categories AS c,
         sum(od.quantity) AS products_sold,
         sum(od.quantity * od.unit_price) AS total_revenue,
         avg(od.quantity * od.unit_price) AS avg_revenue
FROM     categories AS c
         INNER JOIN
         products AS p
         ON c.id = p.category_id
         INNER JOIN
         order_details AS od
         ON od.product_id = p.id
         INNER JOIN
         orders AS o
         ON o.id = od.order_id
WHERE    o.status = 'Completed'
GROUP BY c.id
ORDER BY total_revenue DESC;