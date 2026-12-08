/* Subscription page: show status, submit payment, list history. */
async function loadBilling() {
  const b = await api("/billing/status/");
  document.getElementById("price").textContent = "PKR " + Number(b.price_pkr).toLocaleString();
  const exp = b.expires_at ? new Date(b.expires_at).toLocaleDateString() : "not set";
  document.getElementById("status").innerHTML = b.active
    ? `<span class="badge badge-success">Active</span> Valid until ${esc(exp)}`
    : `<span class="badge badge-danger">Expired or blocked</span> Pay below to restore access.`;
  document.getElementById("rows").innerHTML = b.payments.length ? b.payments.map(p => `
    <tr><td>${esc(new Date(p.created_at).toLocaleDateString())}</td><td>${esc(p.amount_pkr)}</td>
    <td>${esc(p.method)}</td><td>${esc(p.status)}</td></tr>`).join("")
    : `<tr><td colspan="4">No payments yet.</td></tr>`;
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["hr"]);
  if (!user) return;
  buildSidebar(user.role, "billing.html");
  await loadBilling();

  document.getElementById("payForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = document.getElementById("payMsg");
    try {
      const res = await api("/billing/pay/", { method: "POST", body: Object.fromEntries(new FormData(e.target)) });
      msg.className = "form-ok"; msg.textContent = res.message;
      await loadBilling();
    } catch (err) {
      msg.className = "form-error"; msg.textContent = err.message;
    }
  });
  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});