employees <- data.frame(
    name = c("Chloe", "Daniel", "Emma", "Frank"),
    department = c("IT", "Marketing", "IT", "HR"),
    salary = c(20000000, 15000000, 22000000, 18000000)
)

str(employees)

cat("Row: ", nrow(employees), "- Column:", ncol(employees), "\n")


cat("Column: ", names(employees))

