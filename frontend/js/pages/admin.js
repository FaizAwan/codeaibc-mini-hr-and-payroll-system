/* Super admin panel: tenants, plans and payments, all via AJAX. */
async function loadOverview() {
  const o = await api("/superadmin/overview/");
  document.getElementById("stats").innerHTML = [
    ["Companies", o.tenants], ["Active companies", o.active_tenants],
    ["Pending payments", o.pending_payments], ["Approved revenue (PKR)", o.approved_revenue_pkr],
  ].map(([l, v]) => `<div class="card"><div class="stat-value">${esc(v)}</div><div class="stat-label">${esc(l)}</div></div>`).join("");
}

async function loadTenants() {
  const { items } = await api("/superadmin/tenants/");
  document.getElementById("tenantRows").innerHTML = items.map(t => `
    <tr>
      <td>${esc(t.name)}</td><td>${esc(t.email)}</td><td>${esc(t.plan)}</td>
      <td>${t.subscription_expires_at ? esc(new Date(t.subscription_expires_at).toLocaleDateString()) : "—"}</td>
      <td>${t.is_blocked ? '<span class="badge badge-danger">Blocked</span>' : '<span class="badge badge-success">Open</span>'}</td>
      <td><button class="btn btn-sm ${t.is_blocked ? "" : "btn-danger"}" data-block="${t.id}" data-val="${!t.is_blocked}">${t.is_blocked ? "Unblock" : "Block"}</button></td>
    </tr>`).join("") || `<tr><td colspan="6">No companies yet.</td></tr>`;
}

async function loadPayments() {
  const { items } = await api("/superadmin/payments/");
  document.getElementById("paymentRows").innerHTML = items.map(p => `
    <tr>
      <td>${esc(p.tenant)}</td><td>${esc(p.amount_pkr)}</td><td>${esc(p.method)}</td><td>${esc(p.reference)}</td>
      <td><span class="badge ${p.status === "approved" ? "badge-success" : p.status === "rejected" ? "badge-danger" : "badge-warn"}">${esc(p.status)}</span></td>
      <td>${p.status === "pending" ? `<button class="btn btn-sm" data-approve="${p.id}">Approve</button>
           <button class="btn btn-sm btn-outline" data-reject="${p.id}">Reject</button>` : ""}</td>
    </tr>`).join("") || `<tr><td colspan="6">No payments.</td></tr>`;
}

async function loadPlans() {
  const { items } = await api("/superadmin/plans/");
  document.getElementById("planRows").innerHTML = items.map(p => `
    <tr><td>${esc(p.name)}</td><td>${esc(p.price_pkr)}</td><td>${esc(p.max_employees)}</td>
    <td>${p.is_active ? "Yes" : "No"}</td></tr>`).join("") || `<tr><td colspan="4">No plans.</td></tr>`;
}

async function refreshAll() {
  await Promise.all([loadOverview(), loadTenants(), loadPayments(), loadPlans()]);
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["super_admin"]);
  if (!user) return;
  buildSidebar(user.role, "admin.html");
  await refreshAll();

  document.getElementById("tenantRows").addEventListener("click", async (e) => {
    const id = e.target.dataset.block;
    if (!id) return;
    await api(`/superadmin/tenants/${id}/`, { method: "PUT", body: { is_blocked: e.target.dataset.val === "true" } });
    toast("Company status updated");
    await refreshAll();
  });

  document.getElementById("paymentRows").addEventListener("click", async (e) => {
    const ok = e.target.dataset.approve;
    const no = e.target.dataset.reject;
    if (ok) { await api(`/superadmin/payments/${ok}/approve/`, { method: "POST" }); toast("Payment approved, subscription extended"); }
    if (no) { await api(`/superadmin/payments/${no}/reject/`, { method: "POST" }); toast("Payment rejected", false); }
    if (ok || no) await refreshAll();
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});