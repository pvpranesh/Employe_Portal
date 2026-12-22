document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-toggle-password]").forEach((button) => {
    button.addEventListener("click", () => {
      const input = document.getElementById(button.dataset.togglePassword);
      if (!input) return;
      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      button.textContent = showing ? "Show" : "Hide";
    });
  });

  const password = document.querySelector("[data-strength-input]");
  const bar = document.getElementById("strengthBar");
  const label = document.getElementById("strengthLabel");
  if (password && bar && label) {
    password.addEventListener("input", () => {
      const value = password.value;
      let score = 0;
      if (value.length >= 8) score++;
      if (/[A-Z]/.test(value)) score++;
      if (/[0-9]/.test(value)) score++;
      if (/[^A-Za-z0-9]/.test(value)) score++;
      const widths = ["0%", "25%", "50%", "75%", "100%"];
      const labels = ["Use at least 8 characters.", "Weak password", "Fair password", "Good password", "Strong password"];
      bar.style.width = widths[score];
      bar.dataset.level = String(score);
      label.textContent = labels[score];
    });
  }

  document.querySelectorAll(".toast-close").forEach((button) => {
    button.addEventListener("click", () => button.closest(".toast")?.remove());
  });
  document.querySelectorAll(".toast").forEach((toast) => {
    window.setTimeout(() => toast.classList.add("toast-hide"), 5500);
    window.setTimeout(() => toast.remove(), 6200);
  });

  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) {
    menuToggle.addEventListener("click", () => sidebar.classList.toggle("sidebar-open"));
  }

  const registerForm = document.getElementById("registerForm");
  if (registerForm) {
    registerForm.addEventListener("submit", (event) => {
      const first = document.getElementById("password");
      const confirm = document.getElementById("confirm_password");
      if (first && confirm && first.value !== confirm.value) {
        event.preventDefault();
        confirm.setCustomValidity("Passwords do not match.");
        confirm.reportValidity();
      } else if (confirm) {
        confirm.setCustomValidity("");
      }
    });
    document.getElementById("confirm_password")?.addEventListener("input", (event) => {
      event.target.setCustomValidity("");
    });
  }
});
