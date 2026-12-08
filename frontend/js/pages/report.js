/* Monthly report: load with AJAX, then print with the browser print dialog. */
async function loadReport() {
  const month = document.getElementById("month").value || new Date().toISOString().slice(0, 7);
  document.getElementById("month").value = month;
  const data = await api("/reports/monthly/?month=" + encodeURIComponent(month));
  document.getElementById("reportTitle").textContent = `${data.company} — Salary report for ${data.month}`;
  document.getElementById("rows").innerHTML = data.items.length ? data.items.map(s => `
    <tr>
      <td>${esc(s.employee)}</td>
      <td>${esc(s.days_worked)}</td>
      <td>${esc(s.daily_rate_pkr)}</td>
      <td>${esc(s.deductions_pkr)}</td>
      <td>${esc(s.net_pay_pkr)}</td>
    </tr>`).join("") : `<tr><td colspan="5">No salary slips for this month.</td></tr>`;
  document.getElementById("total").textContent = data.total_net;
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["hr", "manager"]);
  if (!user) return;
  buildSidebar(user.role, "report.html");
  document.getElementById("month").value = new Date().toISOString().slice(0, 7);
  document.getElementById("loadBtn").onclick = () => loadReport().catch(e => toast(e.message, false));
  await loadReport();
  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});