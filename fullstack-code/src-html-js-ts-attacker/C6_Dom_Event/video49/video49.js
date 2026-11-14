// DOM đại diện cho toàn bộ phần tử html , là mô hình cây kế thừa
// Lúc này là chúng ta sẽ học cách lấy phần tử html vào file JS ( khác với lúc trước là khai báo JS trong html)

console.log("video49")
const element = document.getElementById("username")
console.log(element)
// document.querySelector(selector) : Dùng để tìm phần tử đầu tiên khớp với CSS selector
const myDiv = document.querySelector(".hoidanit") //  Riêng class phải có dấu .
console.log(myDiv.textContent)
const allMyDiv = document.querySelectorAll(".hoidanit")
console.log(allMyDiv)


