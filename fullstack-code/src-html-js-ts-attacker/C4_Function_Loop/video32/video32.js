console.log("Video 32")
const sum = (a, b, c) => {
    console.log("Run Before")
    if (typeof a !== 'number') {
        return 0; //void
    }
    return a + b + c;
    console.log("Run After") // Unreachable : Không thể với tới 
}
console.log(sum("Cav", 2, 3))
