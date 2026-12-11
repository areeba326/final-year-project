
let waterGlasses = 4;

const waterDisplay = document.getElementById("water");
const addWaterButton = document.getElementById("addWater");

addWaterButton.addEventListener("click", function() {

    if (waterGlasses < 8) {

        waterGlasses++;

        waterDisplay.textContent = waterGlasses;

    } else {

        alert("You have reached your daily water goal!");

    }

});
