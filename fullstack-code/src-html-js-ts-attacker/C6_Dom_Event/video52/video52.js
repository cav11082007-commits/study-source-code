console.log("Video 52")
const myBtnelement = document.getElementById("myBtn")
console.log(myBtnelement)
const myTextElement = document.getElementById("myText") // Video 52
console.log(myTextElement)
const changeBackBtn = document.getElementById("backBtn")
console.log(changeBackBtn)

// Hàm cho nút 1 
const handleClickButton = () => {
    console.log("You have already click this button")
    // myTextElement.innerText = "Just the content changed" // Change the text element
    myTextElement.innerHTML = "<strong>Chào bạn, </strong>, <em>Học lập trình với hocdanit</em>";

}

myBtnelement.addEventListener("click", handleClickButton)

// Hàm cho nút 2 
const handleChangeBackBtn = () => {
    myTextElement.innerText = "Video 52"
}
changeBackBtn.addEventListener("click", handleChangeBackBtn)

