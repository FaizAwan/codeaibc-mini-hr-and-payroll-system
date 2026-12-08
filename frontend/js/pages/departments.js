/* Departments page: add, edit, delete and search with AJAX. */
let allDepts = [];

function drawRows() {
  const q = document.getElementById("search").value.trim().toLowerCase();
  const list = allDepts.filter(d => d.name.toLowerCase().includes(q));
  document.getElementById("rows").innerHTML = list.length ? list.map(d => `
    <tr>
      <td>${esc(d.name)}</td>
      <td>
        <button class="btn btn-sm btn-outline" data-edit="${d.id}">Edit</button>
        <button class="btn btn-sm btn-danger" data-del="${d.id}">Delete</button>
      </td>
    </tr>`).join("") : `<tr><td colspan="2">No departments found.</td></tr>`;
}

async function reload() {
  const res = await api("/departments/");
  allDepts = res.items;
  drawRows();
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser(["hr", "manager"]);
  if (!user) return;
  buildSidebar(user.role, "departments.html");
  await reload();

  document.getElementById("search").addEventListener("input", drawRows);

  document.getElementById("addBtn").onclick = () => {
    openModal("Add department", [{ name: "name", label: "Department name", required: true }], {}, async (data) => {
      await api("/departments/", { method: "POST", body: data });
      toast("Department added");
      await reload();
    });
  };

  document.getElementById("rows").addEventListener("click", async (e) => {
    const editId = e.target.dataset.edit;
    const delId = e.target.dataset.del;
    if (editId) {
      const dept = allDepts.find(d => d.id == editId);
      openModal("Edit department", [{ name: "name", label: "Department name", required: true }], dept, async (data) => {
        await api(`/departments/${editId}/`, { method: "PUT", body: data });
        toast("Department updated");
        await reload();
      });
    }
    if (delId && confirm("Delete this department?")) {
      await api(`/departments/${delId}/`, { method: "DELETE" });
      toast("Department deleted");
      await reload();
    }
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});