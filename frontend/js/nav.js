/* Top navigation of the public site: shows Login/Sign up or Dashboard. */
document.addEventListener("DOMContentLoaded", async () => {
  const box = document.getElementById("authButtons");
  if (!box) return;
  const here = location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav-links a").forEach(a => {
    if (a.getAttribute("href") === here) a.classList.add("active");
  });
  try {
    const { user } = await api("/auth/me/");
    box.innerHTML = user
      ? `<a class="btn btn-sm" href="app/dashboard.html">Dashboard</a>
         <button class="btn btn-sm btn-outline" id="logoutBtn">Logout</button>`
      : `<a class="btn btn-sm btn-outline" href="login.html">Login</a>
         <a class="btn btn-sm" href="signup.html">Sign up</a>`;
    const out = document.getElementById("logoutBtn");
    if (out) out.onclick = async () => { await api("/auth/logout/", { method: "POST" }); location.reload(); };
  } catch (_) {
    box.innerHTML = `<a class="btn btn-sm btn-outline" href="login.html">Login</a>
                     <a class="btn btn-sm" href="signup.html">Sign up</a>`;
  }
});