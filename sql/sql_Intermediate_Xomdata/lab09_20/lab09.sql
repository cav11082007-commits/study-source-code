-- Tìm 5 sản phẩm bán chạy nhất tính theo tổng số lượng đã bán
-- Yêu cầu
-- Cột trả về: product_name, total_sold
-- total_sold: tổng số lượng đã bán của mỗi sản phẩm (cộng dồn từ các dòng chi tiết trong order_details)
-- Hiển thị tên sản phẩm (product_name) thay vì mã sản phẩm
-- Thống kê cho từng sản phẩm, sắp xếp total_sold giảm dần; nếu total_sold bằng nhau thì product_name tăng dần (A→Z)
SELECT   p.product_name,
         sum(o.order_details) AS total_sold
FROM     products AS p
         INNER JOIN
         order_details AS o
         ON p.id = o.product_id
GROUP BY p.product_name
ORDER BY total_sold DESC, p.product_name ASC;


-- limit 5