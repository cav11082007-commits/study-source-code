# Truy cập cột với $ 

employees <- data.frame(
  name = c("Chloe", "Daniel", "Emma", "Frank"),
  department = c("IT", "Marketing", "IT", "HR"),
  salary = c(20000000, 15000000, 22000000, 18000000)
)

cat(employees$name, "\n")
cat("Average salary: ", mean(employees$salary),"\n")

cat("Highest salary: ", max(employees$salary),"\n")
