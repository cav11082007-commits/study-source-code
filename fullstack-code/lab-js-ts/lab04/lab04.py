# # # # student = {
# #  #     "name": "Ca Anh Vu", 
# # # #     "age": 18,
# # # #     "class": "K25414H"
# # # # }
# # # # print(student["name"])

# # # products = [
# # #     {"name": "Táo", "price": 10},
# # #     {"name": "Cam", "price": 15},
# # #     {"name": "Xoài", "price": 20}
# # # ]
# # # for i in products:
# # #     print("i = ", i )
# # #     print(f"Giá trị của price thứ {i} là {i["price"]}")
# # # pricelists = [item["price"] for item in products]
# # # # {"name": "Táo", "price": 10}  
# # # # {"name": "Cam", "price": 15}
# # # # {"name": "Xoài", "price": 20}

# # # print(pricelists)

# # # """ 
# # # Input: 
# # # products = [
# # #     {"name": "Táo", "price": 10},
# # #     {"name": "Cam", "price": 15},
# # #     {"name": "Xoài", "price": 20}
# # # ]

# # # Output: 
# # # [10,15,20]


# # # """
# # products = [
# #     {"name": "Táo", "price": 10, "isStock": True},
# #     {"name": "Cam", "price": 15, "isStock": False},
# #     {"name": "Xoài", "price": 20, "isStock": True}
# # ]
# # # Trả về các product còn hàng tồn kho 
# # in_stock_product = [item for item in products if item["isStock"] == True]
# # print(in_stock_product)
# products = [
#     {"name": "Táo", "price": 10},
#     {"name": "Cam", "price": 15},
#     {"name": "Xoài", "price": 20}
# ]

# # lambda là một anonymous function 
# pricelists = list(map(lambda item: item["price"], products)) # map sẽ ứng dụng hàm item: lấy price của từng product một.
# # Output là một iterator 
# # map là built-in function, ý nghĩa: áp dụng một hàm lên từng phần tử 1 của iterator :
# print(pricelists)

# # map(function, iterator)


# # Hàm đệ quy ( recursive function) . Ngoiaf ra còn có anonymous function, user-defined function, built-in function ( len(), type()....), higher-order function ( hàm bậc cao : map () , reduce(), filter())
# def factorial(n): 
#     if n == 0 :
#         return 1
#     return n*factorial(n-1)



numbers = [1,2,3,4]
print("original numbers: ", numbers)
numberx2 = list(map(lambda x: x*2, numbers))
print("numberx2 : ",numberx2)