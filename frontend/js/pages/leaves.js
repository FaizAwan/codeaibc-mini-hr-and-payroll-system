/* Leave requests: employees request; HR/managers approve, reject, edit, delete. */
let CURRENT_ROLE = "";
let EMPLOYEES = [];

function badge(status) {
  const cls = status === "approved" ? "badge-success" : status === "rejected" ? "badge-danger" : "badge-warn";
  return `<span class="badge ${cls}">${esc(status)}</span>`;
}

async function drawRows() {
  const q = document.getElementById("search").value.trim();
  const { items } = await api("/leaves/?q=" + encodeURIComponent(q));
  const canManage = CURRENT_ROLE !== "employee";
  document.getElementById("rows").innerHTML = items.length ? items.map(l => `
    <tr>
      <td>${esc(l.employee)}</td>
      <td>${esc(l.start_date)}</td>
      <td>${esc(l.end_date)}</td>
      <td>${esc(l.reason)}</td>
      <td>${badge(l.status)}</td>
      <td>
        ${canManage && l.status === "pending" ? `<button class="btn btn-sm" data-approve="${l.id}">Approve</button>
        <button class="btn btn-sm btn-outline" data-reject="${l.id}">Reject</button>` : ""}
        ${canManage ? `<button class="btn btn-sm btn-danger" data-del="${l.id}">Delete</button>` : ""}
      </td>
    </tr>`).join("") : `<tr><td colspan="6">No leave requests.</td></tr>`;
}

async function setStatus(id, status) {
  await api(`/leaves/${id}/`, { method: "PUT", body: { status } });
  toast("Leave " + status);
  await drawRows();
}

document.addEventListener("DOMContentLoaded", async () => {
  const user = await requireUser();
  if (!user) return;
  CURRENT_ROLE = user.role;
  buildSidebar(user.role, "leaves.html");
  if (user.role !== "employee") EMPLOYEES = (await api("/employees/")).items;
  await drawRows();

  let timer;
  document.getElementById("search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(drawRows, 300);
  });

  document.getElementById("addBtn").onclick = () => {
    const fields = [
      { name: "start_date", label: "From", type: "date", required: true },
      { name: "end_date", label: "To", type: "date", required: true },
      { name: "reason", label: "Reason" },
    ];
    if (CURRENT_ROLE !== "employee") {
      fields.unshift({ name: "employee_id", label: "Employee", type: "select",
                       options: EMPLOYEES.map(e => ({ value: e.id, label: e.full_name })) });
    }
    openModal("New leave request", fields, {}, async (data) => {
      await api("/leaves/", { method: "POST", body: data });
      toast("Leave request sent");
      await drawRows();
    });
  };

  document.getElementById("rows").addEventListener("click", async (e) => {
    const t = e.target;
    if (t.dataset.approve) await setStatus(t.dataset.approve, "approved");
    if (t.dataset.reject) await setStatus(t.dataset.reject, "rejected");
    if (t.dataset.del && confirm("Delete this request?")) {
      await api(`/leaves/${t.dataset.del}/`, { method: "DELETE" });
      toast("Request deleted");
      await drawRows();
    }
  });

  document.getElementById("menuBtn").onclick = () => document.getElementById("sidebar").classList.toggle("open");
});