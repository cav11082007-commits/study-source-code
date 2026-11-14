employees <- data.frame(
  name = c("Chloe", "Daniel", "Emma", "Frank"),
  department = c("IT", "Marketing", "IT", "HR"),
  salary = c(20000000, 15000000, 22000000, 18000000)
)

print(employees[1, ]) # Dòng 1 , mọi cột
cat(employees[,2],"\n") # Mọi dòng, cột 2 
cat(employees[1,3],"\n") # Dòng 1 , cột 3
print(employees[1:2, c("name","salary")]) # Dòng 1 và 2 , cột name và department 


