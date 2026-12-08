/* Shared helper: every AJAX call goes through here (fetch with JSON). */
const API = "../api";

function csrfToken() {
  const m = document.cookie.match(/csrftoken=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : "";
}

async function api(path, options = {}) {
  const opts = {
    method: options.method || "GET",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
  };
  if (options.body !== undefined) opts.body = JSON.stringify(options.body);
  const res = await fetch(API + path, opts);
  let data = {};
  try { data = await res.json(); } catch (_) { data = {}; }
  if (!res.ok) {
    const err = new Error(data.error || "Something went wrong.");
    err.status = res.status;
    throw err;
  }
  return data;
}

async function ensureCsrf() {
  try { await api("/auth/csrf/"); } catch (_) { /* ignore */ }
}

/* Escape text before putting it into HTML (prevents XSS). */
function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function toast(message, ok = true) {
  const t = document.createElement("div");
  t.textContent = message;
  t.style.cssText = `position:fixed;bottom:20px;right:20px;padding:12px 18px;border-radius:10px;color:#fff;z-index:99;background:${ok ? "#4f46e5" : "#e11d48"};box-shadow:0 8px 24px rgba(30,27,75,.25)`;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3000);
}

/* Login guard for app pages: sends visitors to login, checks role. */
async function requireUser(allowedRoles) {
  const { user } = await api("/auth/me/");
  if (!user) { location.href = "../login.html"; return null; }
  if (allowedRoles && !allowedRoles.includes(user.role)) { location.href = "dashboard.html"; return null; }
  const nameEl = document.getElementById("userName");
  if (nameEl) nameEl.textContent = `${user.name} (${user.role.replace("_", " ")})`;
  const coEl = document.getElementById("companyName");
  if (coEl) coEl.textContent = user.company;
  return user;
}

/* Sidebar links shown per role */
function buildSidebar(role, active) {
  const menu = [
    { href: "dashboard.html", label: "Dashboard", roles: ["hr", "manager", "employee"] },
    { href: "employees.html", label: "Employees", roles: ["hr", "manager"] },
    { href: "departments.html", label: "Departments", roles: ["hr", "manager"] },
    { href: "attendance.html", label: "Attendance", roles: ["hr", "manager"] },
    { href: "leaves.html", label: "Leave Requests", roles: ["hr", "manager", "employee"] },
    { href: "salaries.html", label: "Salary Slips", roles: ["hr", "manager", "employee"] },
    { href: "report.html", label: "Monthly Report", roles: ["hr", "manager"] },
    { href: "billing.html", label: "Subscription", roles: ["hr"] },
    { href: "admin.html", label: "Super Admin", roles: ["super_admin"] },
  ];
  const box = document.getElementById("sidebarLinks");
  if (!box) return;
  box.innerHTML = menu.filter(m => m.roles.includes(role))
    .map(m => `<a href="${m.href}" class="${m.href === active ? "active" : ""}">${m.label}</a>`).join("");
}

/* Generic table page helper: search + list + add/edit/delete modal forms. */
function openModal(title, fields, initial, onSave) {
  const bg = document.getElementById("modalBg");
  document.getElementById("modalTitle").textContent = title;
  const form = document.getElementById("modalForm");
  form.innerHTML = fields.map(f => {
    const val = initial && initial[f.name] !== undefined ? esc(initial[f.name]) : "";
    if (f.type === "select") {
      const opts = (f.options || []).map(o => `<option value="${esc(o.value)}" ${String(o.value) === String(initial?.[f.name] ?? "") ? "selected" : ""}>${esc(o.label)}</option>`).join("");
      return `<div class="form-row"><label>${f.label}</label><select name="${f.name}">${opts}</select></div>`;
    }
    return `<div class="form-row"><label>${f.label}</label><input name="${f.name}" type="${f.type || "text"}" value="${val}" ${f.required ? "required" : ""}></div>`;
  }).join("") + `<p class="form-error" id="modalError"></p>
    <div style="display:flex;gap:10px;justify-content:flex-end"><button type="button" class="btn btn-outline" id="modalCancel">Cancel</button><button class="btn" type="submit">Save</button></div>`;
  bg.classList.add("open");
  document.getElementById("modalCancel").onclick = () => bg.classList.remove("open");
  form.onsubmit = async (e) => {
    e.preventDefault();
    const data = {};
    new FormData(form).forEach((v, k) => data[k] = v);
    try {
      await onSave(data);
      bg.classList.remove("open");
    } catch (err) {
      document.getElementById("modalError").textContent = err.message;
    }
  };
}