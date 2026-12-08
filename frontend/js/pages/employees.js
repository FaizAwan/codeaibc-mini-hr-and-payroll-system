/* Employees page: add, edit, delete and search with AJAX (no reload). */
let depts = [];

async function loadDepartments() {
  const res = await api("/departments/");
  depts = res.items;
}

function deptOptions() {
  return [{ value: "", label: "— None —" }, ...depts.map(d => ({ value: d.id, label: d.name }))];
}

async function loadRows() {
  const q = document.getElementById("search").value.trim();
  const { items } = await api("/employees/?q=" + encodeURIComponent(q));
  document.getElementById("rows").innerHTML = items.length ? items.map(e => `
    <tr>
      <td>${esc(e.full_name)}</td>
      <td>${esc(e.email)}</td>
      <td>${esc(e.job_title)}</td>
      <td>${esc(e.department)}</td>
      <td>${esc(e.daily_rate_pkr)}</td>
      <td>${e.is_active ? '<span class="badge badge-success">Active</span>' : '<span class="badge">Inactive</span>'}</td>
      <td>
        <button class="btn btn-sm btn-outline" data-edit="${e.id}">Edit</button>
        <button class="btn btn-sm btn-danger" data-del="${e.id}">Delete</button>
      </td>
    </tr>`).join("") : `<tr><td colspan="7">No employees found.</td></tr>`;
}

function fields() {
  return [
    { name: "full_name", label: "Full name", required: true },
    { name: "email", label: "Email", type: "email", required: true },
    { name: "phone", label: "Phone" },
    { name: "job_title", label: "Job title" },
    { name: "department_id", label: "Department", type: "select", options: deptOptions() },
    { name: "daily_rate_pkr", label: "Daily rate (PKR)", type: "number" },
    { name: "joined_on", label: "Joined on", type: "date" },
  ];
}

let items = [];

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["hr", "manager"]);
  if (!user) return;
  buildSidebar(user.role, "employees.html");
  await loadDepartments();
  await loadRows();

  let timer;
  document.getElementById("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(loadRows, 300); // search as you type
  });

  document.getElementById("addBtn").onclick = () => {
    openModal("Add employee", fields(), {}, async (data) => {
      await api("/employees/", { method: "POST", body: data });
      toast("Employee added");
      await loadRows();
    });
  };

  document.getElementById("rows").addEventListener("click", async (e) => {
    const editId = e.target.dataset.edit;
    const delId = e.target.dataset.del;
    if (editId) {
      const { items } = await api("/employees/");
      const emp = items.find(x => x.id == editId);
      openModal("Edit employee", fields(), emp, async (data) => {
        data.is_active = true;
        await api(`/employees/${editId}/`, { method: "PUT", body: data });
        toast("Employee updated");
        await loadRows();
      });
    }
    if (delId && confirm("Delete this employee? This also removes their records.")) {
      await api(`/employees/${delId}/`, { method: "DELETE" });
      toast("Employee deleted");
      await loadRows();
    }
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});