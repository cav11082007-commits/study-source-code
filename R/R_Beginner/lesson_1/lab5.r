# Khi hai vector khác độ dài, r tự lặp lại vector ngắn cho đủ - gọi là recycling

x <- c(1,2,3,4,5,6)
y <- c(10,20)
c(x*y,"\n")

# Nếu độ dài không chia hết cho nhau 

g <- c(1,2,3,4,5,6)
y <- c(10,20,30,40)
cat(g*y,"\n")
