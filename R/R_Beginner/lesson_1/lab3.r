score <- c(8,7,9,6,10)

cat(score >=8, "\n") # Trả ra TRUE FALSE TRUE FALSE TRUE 
cat(score[score >= 8],"\n") # Duyệt từng số rồi in ra số thỏa điều kiện 
cat(sum(score >= 8),"\n")  # Đếm số phần tử True


