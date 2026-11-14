// console.log("Video 44");
// const sv1 = {
//     username: "Ca Anh Vu",
//     score: 10

// }
// const sv2 = {
//     username: "Nguyen Duong Bao Lam",
//     score: 9

// }
// const sinhvien = [sv1, sv2]
// console.log(">>> Check sinhvien:", sinhvien)
// sinhvien.forEach((item, index) => {
//     console.log(">>> index = ", index, " name = ", item.username)
// })
// For loop trong duyệt phần tử của key 
const person = {
    email: "cav11082007@gmail.com",
    age: 25,
    address: "vietnam"
}
for (let key in person) {
    console.log(key, person[key]);
}

for (let value of Object.values(person)) {
    console.log(value);
}

for (let [key, value] of Object.entries(person)) {
    console.log(key, value);
}






