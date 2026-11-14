# Asynchronous:
Trong mô hình bất đồng bộ , một số tác vụ có thể chạy nền ( non-blocking), cho phép chương trình tiếp tục thực hiện các đoạn mã khác mà không phải chờ đợi hoàn tất.

# promise:
-Promise là một đối tượng đại diện cho một giá trị sẽ có trong tương lai , thường là kết quả của các 
tác vụ bất đồng bộ như:
+ Gọi API
+ Đọc file
+ Truy vấn cơ sở dữ liệu 

# 3 trạng thái của promise
- pending: Chưa có kết quả - đang xử lí 
- fulfilled: Thành công - trả về kết quả ( resolve)
- rejected: Thất bại - trả về lỗi ( reject)
