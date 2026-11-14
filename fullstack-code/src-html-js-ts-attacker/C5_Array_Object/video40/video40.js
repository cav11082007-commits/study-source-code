const scores = [1, 4, 5, 7, 10]
const scorex2 = scores.map((element, index) => {
    return element * 2; // Duyệt từng phần tử và * 2 và in kết quả sau khi đã nhân cho 2 ra màn hình
})
console.log(" score = ", scores)
console.log(" scorex2 =", scorex2)
console.log("===================")

const gpa = [1, 2, 3, 4, 5]
console.log("gpa = ", gpa)
gpa.forEach((value, index) => {
    console.log("index = ", index, "value = ", value)
})


