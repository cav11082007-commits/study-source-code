console.log("lab 01")
const fullname = "Ca Anh Vu";
const birthYear = 2007;
const isStudent = false;
const today = new Date();
console.log(today)
const currentYear = today.getFullYear();
console.log(currentYear)
console.log(currentYear, typeof currentYear)
const calculatedAge = currentYear - birthYear;
console.log(calculatedAge);
console.log(`
Tên: ${fullname}
Tuổi: ${calculatedAge}
Sinh viên: ${isStudent}`)


