/* Contact form (AJAX) and signup/login forms. */
document.addEventListener("DOMContentLoaded", () => {
  const contact = document.getElementById("contactForm");
  if (contact) {
    contact.addEventListener("submit", async (e) => {
      e.preventDefault();
      const msg = document.getElementById("contactMsg");
      const data = Object.fromEntries(new FormData(contact));
      try {
        const res = await api("/public/contact/", { method: "POST", body: data });
        msg.className = "form-ok"; msg.textContent = res.message;
        contact.reset();
      } catch (err) {
        msg.className = "form-error"; msg.textContent = err.message;
      }
    });
  }

  const signup = document.getElementById("signupForm");
  if (signup) {
    signup.addEventListener("submit", async (e) => {
      e.preventDefault();
      const msg = document.getElementById("formMsg");
      const data = Object.fromEntries(new FormData(signup));
      try {
        const res = await api("/auth/signup/", { method: "POST", body: data });
        msg.className = "form-ok"; msg.textContent = res.message;
        setTimeout(() => location.href = "login.html", 1500);
      } catch (err) {
        msg.className = "form-error"; msg.textContent = err.message;
      }
    });
  }

  const login = document.getElementById("loginForm");
  if (login) {
    login.addEventListener("submit", async (e) => {
      e.preventDefault();
      const msg = document.getElementById("formMsg");
      const data = Object.fromEntries(new FormData(login));
      try {
        await api("/auth/login/", { method: "POST", body: data });
        location.href = "app/dashboard.html";
      } catch (err) {
        msg.className = "form-error"; msg.textContent = err.message;
      }
    });
  }
});