console.log("Video 43")
const person = {
    name1: "Ca Anh Vu",
    age: 25
} // Giống như Python , nhưng trong JavaScript cái này là đối tượng, khác với dict 
console.log("person before:", person)
// Get data
console.log("age: ", person.age) // Không được trong Python
console.log("age order method: ", person["name1"]) // Giống như Python 
// Set data .element method 
person.address = "hanoi"
console.log("person after:", person)
// Set data [] method
person["language"] = "vietnamese"
console.log("person after add language: ", person)
// Xóa attribute 
delete person.address
console.log("person after delete address:", person)





