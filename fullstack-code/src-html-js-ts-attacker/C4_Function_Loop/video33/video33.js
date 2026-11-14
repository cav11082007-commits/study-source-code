console.log("Video 33")
// Global Scope
let globalVar = "Tôi là biến toàn cục"; //
function show() {
    console.log(globalVar); // Truy cập được

}
show()
console.log(globalVar); // Truy cập được biến globalVar

// Function scope
function sayHi() {
    let name10 = "Xin chào các bạn"
    console.log("Hi", name10);
}
sayHi()
console.log(name10); // Lỗi: name is not defined 


// Block Scope
// function sum(a, b) {
//     if () {
//         let c = 10, d = 10
//         return c + d ;
//     }
//     console.log(c + d);
//     return a + b;
// }
