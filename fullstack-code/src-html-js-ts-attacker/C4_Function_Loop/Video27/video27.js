console.log("Video 27")
//score: Gioi, Kha, Trung Binh, Yeu
const score = 1;
switch (true) {
    case (score >= 8 && score <= 10): // Giá trị trả ra là true 
        console.log("Gioi")
        break; // Giúp thoát khỏi vòng lặp, không thực thi khối code bên dưới 

    case (score >= 6 && score < 8):
        console.log("Kha")
        break;
    case (score >= 4 && score < 6):
        console.log("Trung  Binh")
        break;

    default: // Nếu không có trường hợp nào ở trên thì chạy vào default
        console.log("Yeu")

}
