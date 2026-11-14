console.log("Lab 05")
const inputUsernameElement = document.getElementById("username")
const inputPasswordElement = document.getElementById("password")
const signButton = document.getElementById("loginButton")
signButton.addEventListener("click", () => {
    const username = inputUsernameElement.value;
    const password = inputPasswordElement.value;

    if (username === "cav11082007@gmail.com" && password === "11082007") {
        alert("Sign in successfully")
        window.location.href = "success.html"
    } else {
        alert("Username/password is not correct");
        inputUsernameElement.style.borderColor = "red";
        inputPasswordElement.style.borderColor = "red";

    }
})




