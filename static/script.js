function goHome() {
  window.scrollTo({
    top: 0,
    behavior: "smooth",
  });
}

function goHighlight() {
  const el = document.getElementById("highlight");
  if (el) el.scrollIntoView({ behavior: "smooth" });
}

function goSale() {
  const el = document.getElementById("sale");
  if (el) el.scrollIntoView({ behavior: "smooth" });
}

function openPopup() {
  const popup = document.getElementById("popup");
  if (popup) popup.style.display = "flex";
}

function closePopup() {
  const popup = document.getElementById("popup");
  if (popup) popup.style.display = "none";
}

function _installPopupHandlers() {
  const popup = document.getElementById("popup");
  if (!popup) return;

  popup.addEventListener("click", (e) => {
    if (e.target === popup) closePopup();
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closePopup();
  });
}

document.addEventListener("DOMContentLoaded", () => {
  _installPopupHandlers();
});
