console.log("Video 55")
const submitBtn = document.getElementById("submitID")
const input = document.getElementById("nameID")
const prevElement = document.getElementById("prevID")
const prevName = localStorage.getItem("hoidanit")
// Lấy dữ liệu trong localStorage với thuộc tính là "hoidanit"
if (prevName) {
    // Nếu có dữ liệu prevName khác null thì hiển thị ra prevElement
    prevElement.innerHTML = `<b>${prevName}</b>`
}
submitBtn.addEventListener("click", () => {
    // console.log(input.value)
    localStorage.setItem("hoidanit", input.value)
    document.getElementById("messageID").innerHTML = `<b>${input.value}</b>`
    // document.getElementById("message") ra được thẻ html
    // Thay đổi nội dung bên trong 1 thẻ 
})




