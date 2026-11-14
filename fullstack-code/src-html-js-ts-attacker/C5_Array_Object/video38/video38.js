console.log("Video 38")
const name = ["Ca", "Anh", "Vu"]
console.log(name[2]);
console.log(name[5]);

// Update elements, tương tự như list trong python 
name[2] = "update name";
console.log(name)
// Thêm phần tử vào cuối mảng 
name.push(true, 123)
console.log(name)
// Thêm phần tử vào đầu mảng 
name.unshift(null);
console.log("After: ", name);
// Remove the last element in the array
name.pop()
console.log("After 1: ", name)
name.unshift(12);
// Add new element to the start of an array 
console.log("After 2:", name)
