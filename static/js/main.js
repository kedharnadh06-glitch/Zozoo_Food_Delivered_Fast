// ZOZOO — small global JS enhancements
document.addEventListener("DOMContentLoaded", () => {
  // Toast auto-dismiss for Django messages after 4s
  document.querySelectorAll(".alert").forEach((el) => {
    setTimeout(() => {
      el.classList.remove("show");
      el.addEventListener("transitionend", () => el.remove());
    }, 4000);
  });

  // Dark mode toggle (persisted in-memory for the session only)
  const darkToggle = document.getElementById("darkModeToggle");
  if (darkToggle) {
    darkToggle.addEventListener("click", () => document.body.classList.toggle("dark-mode"));
  }
});
