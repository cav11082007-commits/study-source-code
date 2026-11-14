score <- c(8,7,9,6,10)
cat("Sum: ",sum(score),"\n")
cat("Mean: ",mean(score),"\n")
cat("Median: ", median(score),"\n")
cat("Std dev: ",sd(score),"\n")
cat("Sorted: ",sort(score))

cat("Top-down",sort(score,decreasing = TRUE), "\n")

cat("Var: ",sqrt(var(score)))



