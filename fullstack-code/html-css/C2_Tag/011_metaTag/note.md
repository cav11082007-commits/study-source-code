# 1. Metadata là gì ?

- Metadata = Data of data - dữ liệu mô tả về dữ liệu
- Trong HTML, metadata thường được khai báo ở thẻ <head></head>
  Ex:
    <html lang="en">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
    </head>
    <body>

</body>
</html>

# 2. Cú pháp của metadata

Cú pháp:

<meta name="description" content="Website học lập trình>
Trong đó: 
- name: Tên loại thông tin 
- content: Giá trị của thông tin 
Lưu ý:
- metadata là một void element nên không cần thẻ đóng

# 3. http-equiv = "X-UA-Compatible" - tương thích trình duyệt

<meta http-equiv = "X-UA-Compatible" content = "IE=edge">
Trong đó:
- http: hypertext tranfser protocol, giao thức truyền tải siêu văn bản 
- equiv: Equivalent, tương đương
- UA: User Agent, tác nhân người dùng, ví dụ trình duyệt 
- IE: Internet Explorer, trình duyệt Internet Explorer
- Compatible: Tương thích

# 4. viewport - Cửa sổ nhìn, một trong những thiết lập cho vùng hiển thị cho website ở các thiết bị khác nhau

- Motivation: Nếu không khai báo cái này có thể làm cho website hiển thị tốt ở máy tính nhưng không hiển thị tốt ở trên điện thoại
- Ví dụ thực tế:
  <meta
                  name="viewport"
                  content="width=device-width, initial-scale=1.0"
              >
  Trong đó:
- Tên của thông tin là viewport
- Nội dung của thông tin là "Chiều rộng sẽ bằng chiều rộng của thiết bị", "Tỷ lệ ban đầu là 100%, tức là không có zoom gì"

# 5. http-equiv = "refresh"

- Mục đích: Thiết lập một số hành vi của trình duyệt ngay trên trang web html
  <meta http-equiv="refresh" content="30">: Tự động tải lại trang web sau mỗi 30 giây.

<meta http-equiv ="refresh" content ="5;url=about.html">: Sau 5s, chuyển đến trang about.html

# 6. SEO - Tối ưu hóa công cụ tìm kiếm

## 6.1. SEO là gì ?

- SEO - Search Engine Optimization: Tối ưu hóa công cụ tìm kiếm
- Mục tiêu: SEO giúp các công cụ tìm kiếm hiểu nội dung website, đồng thời cải thiện khả năng website xuất hiện trong những kết quả tìm kiếm phù hợp.

## 6.2. Ba thành phần quan trọng của SEO

- title: Phần hiển thị màu xanh biển đậm trong kết quả tìm kiếm tạo ra
- <meta name="description" content="Học HTML-CSS từ cơ bản đến nâng cao">
- <meta name=">

## 6.3. Open Graph và Twitter Card

- Khi gửi một đường link qua zalo, facebook, hoặc Linkedln; đường link có thể hiển thị ở dạng một thẻ xem trước. Đó là chức năng của Open Graph

### 6.3.1. Open Graph Protocol (OGP)

- OGP là một giao thức metadata giúp mô tả trang web khi được chia sẻ trên các nền tảng hỗ trợ.

<meta property="og:title" content="Khóa học HTML,CSS">
<meta property="og:type" content="website">
<meta property="og:url" content="https://example.com/">
<meta property="og:image" content="https://example.com/cover.jpg">
<meta property="og:description" content="Học lập trình cơ bản">
<meta property="og:site_name" content="Vu Learning">
<meata property="og:locale" content="vi_VN">

Trong đó:

- og:title : Tiêu đề khi chia sẻ
- og:type : Loại nội dung; website, article...
- og:url : Địa chỉ chính thức của trang
- og:image : Hình ảnh đại diện
- og:description : Nội dung mô tả
- og:site_name : Tên website
- og:locale : Ngôn ngữ và khu vực
- og:image:alt : Văn bản mô tả hình ảnh
- fb:admins : Thông tin quản trị liên quan đến Facebook trong một số tích hợp cũ
  \*Lưu ý:
- Theo đặc tả của Open Graph thì 4 thành phần bắt buộc là og:title, og:type, og:image, og: url

### 6.3.2. Twitter Card (X Card)

- Twitter Card cũng có mục đích tương tự Open Graph, nhưng được thiết kế cho nền tảng Twitter, nay là X
  VD:
    <!-- Kiểu thẻ xem trước có hình ảnh lớn -->
    <meta name="twitter:card" content="summary_large_image">

<!-- Tiêu đề -->
<meta name="twitter:title" content="Khóa học HTML CSS">

<!-- Mô tả -->
<meta name="twitter:description" content="Học lập trình thực tế.">

<!-- Hình ảnh -->
<meta name="twitter:image" content="https://example.com/cover.jpg">

<!-- Tài khoản tác giả -->
<meta name="twitter:creator" content="@your_username">

<!-- Tài khoản đại diện website -->
<meta name="twitter:site" content="@your_website">

### 6.3.3. Phân biệt name, property và content

- name: Tên của thông tin
- property: Khai báo tên của thuộc tính cho open graph
-
