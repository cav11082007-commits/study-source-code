console.log("Video 62")
// console.log("1")
// // async, bài toán đặt ra là sử dụng promise để làm cho việc số 3 muốn chạy ra phải phụ thuộc vào số 2 chạy xong

// console.log("3")
// // 
const myPromise = () => {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            console.log("2 with promise")
            // return 
            resolve("hoidanit")
        }, 2000)
    })
}
myPromise()
console.log(myPromise())

