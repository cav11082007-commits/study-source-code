employees <- data.frame(
    name = c("Chloe", "Daniel", "Emma", "Frank"),
    department = c("IT", "Marketing", "IT", "HR"),
    salary = c(20000000, 15000000, 22000000, 18000000)
)
print(employees)
str(employees)
it <- employees[employees$department == "IT", ] # Những nhân viên có phòng ban là IT, in toàn bộ cột
print(it)

high_paid <- employees[employees$salary > 18000000, ]
print(high_paid$name)

result <- subset(employees, department == "IT" & salary > 20000000)
print(result) # Nhưng cái này nó sẽ không in ra được cột theo chủ đích mà in hết

