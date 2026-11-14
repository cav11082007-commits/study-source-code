console.log("lab04")
const pr1 = {
    name: "Ao thun",
    price: 500,
    isStock: true
}

const pr2 = {
    name: "Ao so mi ",
    price: 600,
    isStock: true
}

const pr3 = {
    name: "Ao sweater",
    price: 400,
    isStock: false
}

const pr4 = {
    name: "Quan kaki",
    price: 1000,
    isStock: false
}

const products = [pr1, pr2, pr3, pr4]
// Yêu cầu 1 
console.log(">>> Original: ", products)
console.log("=========================")
// Yêu cầu 2 
const firstProduct = products[0];
console.log("1. First product name: ", firstProduct.name)
console.log("=============================")
// Yêu cầu 3 
// pr2.price = 150; // Nó sửa luôn cái ban đầu do nó tham chiếu giá trị 
// console.log("2. Update price pr2 = 150 ", pr2.name)
// console.log("==============================")
// Cách xử lí ok hơn 
const product_2 = [pr1, {
    name: pr2.name,
    price: 150,
    isStocck: pr2.isStock
}, pr3, pr4]
console.log("2. Update price product 2 = 150 ", pr2.name)
console.log("==============================")
// Yêu cầu 4
products.push({
    name: "last product",
    price: 1000,
    isStock: true
})
console.log(">>> New product when add to the last: ", products)
console.log("==============================")
// Yêu cầu 5, remove the last item
products.pop()
console.log("Product after removing the last item", products)
console.log("========================")
// Yêu cầu 6. Dùng forEach để in ra tên tất cả sản phẩm 
products.forEach((value, index) => {
    console.log("index = ", index, " value = ", value)
})
console.log("===============================")
products.map((value, index) => {
    console.log("index = ", index, "value = ", value)

})
// ==> Arrow function ở cả map và forEach là như nhau.
// Yêu cầu 7. Dùng map để duyệt phần tử price, và in ra pricelist của product
console.log("===================================")
const pricelists = products.map((value, index) => {
    return value.price
})
console.log(" 6. price list = ", pricelists)




// Yêu cầu 8. Lấy ra sản phẩm còn hàng
console.log("====================================")
const inProductStocks = products.filter((item, index) => // Nếu viêt arrow function thì biểu thức sau dấu mũi tên nếu không có {} thì sẽ được return mặc đinh
    item.isStock === true // Được ngầm hiểu là return
)

console.log("7. product is in stock: ", inProductStocks)
console.log("=============================")
// Dùng vòng lặp for-in để duyệt qua thuộc tính của sản phẩm đầu tiên
for (const key in pr1) {
    console.log(`Thuộc tính ${key} là ${pr1[key]}`) // key ở đây đã được xác định là thuộc tính có " " kẹp hai bên
}
