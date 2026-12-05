document.addEventListener("DOMContentLoaded", () => {
  const pulseBar = document.querySelector(".pulse-bar");
  const inputs = document.querySelectorAll(".input-field");

  inputs.forEach((input) => {
    input.addEventListener("focus", () => {
      if (pulseBar) {
        pulseBar.style.animationDuration = "1.4s";
      }
    });
    input.addEventListener("blur", () => {
      if (pulseBar) {
        pulseBar.style.animationDuration = "3.5s";
      }
    });
  });
});