-- Xây dựng báo cáo đánh giá sản phẩm kèm danh mục , điểm trung bình và số lượt đánh giá
SELECT   p.product_name,
         c.category_name,
         avg(r.rating) AS avg_score,
         count(r.id) AS num_reviews
FROM     categories AS c
         INNER JOIN
         products AS p
         ON c.id = p.category_id
         INNER JOIN
         reviews AS r
         ON p.id = r.product_id
GROUP BY p.product_name, c.category_name
HAVING   count(r.id) >= 2
ORDER BY avg_score DESC, num_reviews DESC, p.product_name ASC;