# Truy cập phần tử - index từ 1 
score <- c(8,7,9,6,10)
cat(score[1],"\n")
cat(score[length(score)],"\n")
cat(score[2:4],"\n")
cat(score[c(1,3,5)],"\n") # Chọn nhiều vị trí
cat(score[-1],"\n") # Bỏ phần tử đầu tiên. Loại bỏ vị trí đầu tiên, không phải giống Python sẽ truy cập số 10

