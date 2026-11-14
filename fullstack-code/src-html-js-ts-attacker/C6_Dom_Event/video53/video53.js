console.log("Video 53")

const myTextElement = document.getElementById("myText")
console.log(myTextElement)

const colorChangeElement = document.getElementById("colorBtn")
console.log(colorChangeElement)

const backButton = document.getElementById("backBtn")
console.log(backButton)

colorChangeElement.addEventListener("click", () => {
    console.log("You have already change color")
    myTextElement.style.color = "red"
    myTextElement.style.backgroundColor = "yellow"
    myTextElement.classList.add("hoidanit", "eric") // . stimulate with object
})

backButton.addEventListener("click", () => {
    myTextElement.style.color = "black"
    myTextElement.style.backgroundColor = "white"
    myTextElement.classList.remove("hoidanit", "eric")
    // Or: myTextElement.style.backgroundColor = "unset"
})
