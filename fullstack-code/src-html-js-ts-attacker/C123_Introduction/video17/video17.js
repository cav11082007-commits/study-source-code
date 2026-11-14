// Cú pháp cũ 
var name1 = "CAV1"; // Dễ bị lỗi do phạm vi sử dụng rộng , phạm vi sử dụng không kiểm soát được
console.log(name1);

// Cú pháp mới 1 
const name2 = "CAV2"; // Không thể gán lại giá trị cho biến name2, 
console.log(name2); // In ra name2 ra màn hình 

// Cú pháp mới 2
let name3 = "CAV3"; // Có thể gán lại giá trị cho biến name3, kiểm soát được phạm vi function dễ hơn 
console.log(name3);

// Ví dụ cho trường hợp lỗi khi gán lại giá trị cho biến const
// const myAge = 18;
// myAge = 25;
// console.log(myAge); // Lỗi vì không thể gán lại giá trị cho biến myAge

let age = 18;
age = 17;
console.log(age); // In ra age ra màn hình

