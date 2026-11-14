console.log("Video 41")
const ages = [10, 20, 30]
const agesx2 = ages.map((element, index) => {
    return element * 2;
})
const agesGreaterThan18 = agesx2.filter((item, index) => {
    return item > 18;
})

console.log(" original = ", ages);
console.log(" agesx2 = ", agesx2);
console.log(" agesGreaterThan18 = ", agesGreaterThan18);
