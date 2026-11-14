console.log("Video 51")
/* addEventListener() ?
- Là phương thức tiêu chuẩn và hiện đại để gắn sự kiện
vào phần tử HTML.
- Cú pháp element.addEventListener("eventname",function)
*/
const element = document.getElementById("clickmeBtn")
console.log(element)
const handleClickBtn = () => {
    console.log("You click a button")
} // Không hoạt động tốt được
element.addEventListener("click", handleClickBtn())



// Click tuân theo chuẩn DOM event, tức là không được đặt tên tùy tiện
// Nếu như handleClickBtn() có dấu đóng & mở ngoặc thì code sẽ thực thi từ trên xuống dưới và chạy cái hàm này ngay
// Nhưng nếu handleClickBtn không có dấu đóng & mở ngoặc thì code sẽ không thực thi cho đến khi ngườ dùng bấm vào nút
// Output sẽ khác nhau ở chỗ : 1 là không có thêm số lần tương tác ( không có lịch sử))
// 2 là có số lần tương tác