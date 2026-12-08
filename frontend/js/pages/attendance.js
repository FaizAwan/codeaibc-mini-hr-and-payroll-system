/* Attendance page: mark, edit, delete and search with AJAX. */
let employees = [];
const statusLabel = { present: "Present", absent: "Absent", half: "Half Day" };

function statusOptions() {
  return Object.entries(statusLabel).map(([value, label]) => ({ value, label }));
}

async function drawRows() {
  const q = document.getElementById("search").value.trim();
  const { items } = await api("/attendance/?q=" + encodeURIComponent(q));
  document.getElementById("rows").innerHTML = items.length ? items.map(a => `
    <tr>
      <td>${esc(a.employee)}</td>
      <td>${esc(a.date)}</td>
      <td><span class="badge ${a.status === "present" ? "badge-success" : a.status === "absent" ? "badge-danger" : "badge-warn"}">${statusLabel[a.status] || esc(a.status)}</span></td>
      <td>
        <button class="btn btn-sm btn-outline" data-edit="${a.id}">Edit</button>
        <button class="btn btn-sm btn-danger" data-del="${a.id}">Delete</button>
      </td>
    </tr>`).join("") : `<tr><td colspan="4">No attendance records.</td></tr>`;
}

function fields(isEdit) {
  const base = [
    { name: "date", label: "Date", type: "date", required: true },
    { name: "status", label: "Status", type: "select", options: statusOptions() },
  ];
  if (isEdit) return base;
  return [{ name: "employee_id", label: "Employee", type: "select",
            options: employees.map(e => ({ value: e.id, label: e.full_name })) }, ...base];
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["hr", "manager"]);
  if (!user) return;
  buildSidebar(user.role, "attendance.html");
  employees = (await api("/employees/")).items;
  await drawRows();

  let timer;
  document.getElementById("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(drawRows, 300);
  });

  document.getElementById("addBtn").onclick = () => {
    openModal("Mark attendance", fields(false), { date: new Date().toISOString().slice(0, 10), status: "present" },
      async (data) => {
        await api("/attendance/", { method: "POST", body: data });
        toast("Attendance saved");
        await drawRows();
      });
  };

  document.getElementById("rows").addEventListener("click", async (e) => {
    const editId = e.target.dataset.edit;
    const delId = e.target.dataset.del;
    if (editId) {
      const { items } = await api("/attendance/");
      const rec = items.find(x => x.id == editId);
      openModal("Edit attendance", fields(true), rec, async (data) => {
        await api(`/attendance/${editId}/`, { method: "PUT", body: data });
        toast("Attendance updated");
        await drawRows();
      });
    }
    if (delId && confirm("Delete this record?")) {
      await api(`/attendance/${delId}/`, { method: "DELETE" });
      toast("Record deleted");
      await drawRows();
    }
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});