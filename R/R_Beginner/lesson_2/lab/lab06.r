employees <- data.frame(
  name = c("Chloe", "Daniel", "Emma", "Frank"),
  salary = c(20000000, 15000000, 22000000, 18000000)
)

employees$bonus <- employees$salary * 0.1
employees$total <- employees$salary + employees$bonus
print(employees)