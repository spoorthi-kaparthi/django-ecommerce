document.addEventListener("DOMContentLoaded", function () {
    const quantityInput = document.querySelector("#quantity");
    const increaseButton = document.querySelector("#increase");
    const decreaseButton = document.querySelector("#decrease");

    if (increaseButton && quantityInput) {
        increaseButton.addEventListener("click", function () {
            let quantity = parseInt(quantityInput.value);
            let max = parseInt(quantityInput.max);

            if (quantity < max) {
                quantityInput.value = quantity + 1;
            }
        });
    }

    if (decreaseButton && quantityInput) {
        decreaseButton.addEventListener("click", function () {
            let quantity = parseInt(quantityInput.value);

            if (quantity > 1) {
                quantityInput.value = quantity - 1;
            }
        });
    }
});