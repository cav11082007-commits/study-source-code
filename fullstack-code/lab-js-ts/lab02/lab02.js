// avg function
console.log("lab03")
function avg(a, b, c) {
    return (a + b + c) / 3
}
const diemtrungbinh = avg(1, 2, 3);
console.log(diemtrungbinh)

// classify function
function classify(score) {
    if (score >= 9) {
        return "xuat sac";
    } else if (score >= 8 && score < 9) {
        return "Gioi";
    } else if (score >= 6.5 && score < 8) {
        return "Kha";
    }
    else {
        return "Trung Binh";
    }
}
const xeploai = classify(diemtrungbinh)

console.log(`
Điểm trung bình: ${diemtrungbinh}
Xếp loại ${xeploai}
`)

