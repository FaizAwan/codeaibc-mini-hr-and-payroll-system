/* Salary slips: HR creates, edits and deletes; employees see their own slips. */
let ROLE = "";
let EMPLOYEES = [];

async function drawRows() {
  const q = document.getElementById("search").value.trim();
  const { items } = await api("/salaries/?q=" + encodeURIComponent(q));
  document.getElementById("rows").innerHTML = items.length ? items.map(s => `
    <tr>
      <td>${esc(s.employee)}</td>
      <td>${esc(s.month)}</td>
      <td>${esc(s.days_worked)}</td>
      <td>${esc(s.daily_rate_pkr)}</td>
      <td>${esc(s.deductions_pkr)}</td>
      <td><strong>${esc(s.net_pay_pkr)}</strong></td>
      <td>
        ${ROLE === "hr" ? `<button class="btn btn-sm btn-outline" data-edit="${s.id}">Edit</button>
        <button class="btn btn-sm btn-danger" data-del="${s.id}">Delete</button>` : ""}
      </td>
    </tr>`).join("") : `<tr><td colspan="7">No salary slips.</td></tr>`;
}

function fields(isEdit) {
  const base = [
    { name: "days_worked", label: "Days worked", type: "number", required: true },
    { name: "daily_rate_pkr", label: "Daily rate (PKR)", type: "number" },
    { name: "deductions_pkr", label: "Deductions (PKR)", type: "number" },
  ];
  if (isEdit) return base;
  return [
    { name: "employee_id", label: "Employee", type: "select", options: EMPLOYEES.map(e => ({ value: e.id, label: e.full_name })) },
    { name: "month", label: "Month (YYYY-MM)", required: true },
    ...base,
  ];
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser();
  if (!user) return;
  ROLE = user.role;
  buildSidebar(user.role, "salaries.html");
  if (ROLE === "hr") {
    EMPLOYEES = (await api("/employees/")).items;
    document.getElementById("addBtn").style.display = "";
  } else {
    document.getElementById("addBtn").style.display = "none";
  }
  await drawRows();

  let timer;
  document.getElementById("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(drawRows, 300);
  });

  document.getElementById("addBtn").onclick = () => {
    const month = new Date().toISOString().slice(0, 7);
    openModal("New salary slip", fields(false), { month, days_worked: 26 }, async (data) => {
      await api("/salaries/", { method: "POST", body: data });
      toast("Salary slip saved");
      await drawRows();
    });
  };

  document.getElementById("rows").addEventListener("click", async (e) => {
    const editId = e.target.dataset.edit;
    const delId = e.target.dataset.del;
    if (editId) {
      const { items } = await api("/salaries/");
      const rec = items.find(x => x.id == editId);
      openModal("Edit salary slip", fields(true), rec, async (data) => {
        await api(`/salaries/${editId}/`, { method: "PUT", body: data });
        toast("Salary updated");
        await drawRows();
      });
    }
    if (delId && confirm("Delete this slip?")) {
      await api(`/salaries/${delId}/`, { method: "DELETE" });
      toast("Slip deleted");
      await drawRows();
    }
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});