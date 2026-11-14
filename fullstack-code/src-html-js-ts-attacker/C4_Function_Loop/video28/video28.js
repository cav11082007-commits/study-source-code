console.log("video26")
// For loop
// for (let i = 0; i <= 5; i++) {
//     console.log("i=", i)
// }

// let score = 0
// while (score <= 5) {
//     console.log("score =", score)
//     score++;
// }

// do-while : Cho dù điều kiện là đúng hay sai thì vòng lặp do-while đều chạy đúng 1 lần
let score = 10;
let score1 = 0; // Điều kiện sai và in ra check score1: 0, in ra cái giá trị gán ban đầu vì code nó chạy từ trên xuống dưới , do trước rồi mới while
do {
    console.log(">>> check score1: ", score1) // Ứng dụng: Xem thử khối code đã chạy đến đâu rồi. 
    score1--;
} while (score1 >= 105);


