/* Student daily logs: client validation, async filtering, inline delete. */
(function () {
  "use strict";

  const form = document.getElementById("logForm");
  const clockIn = document.getElementById("id_clock_in");
  const clockOut = document.getElementById("id_clock_out");
  const clockOutError = document.getElementById("clockOutError");
  const workDate = document.getElementById("id_work_date");
  const tasks = document.getElementById("id_tasks");
  const tasksError = document.getElementById("tasksError");

  // -------------------------------------------------- Client-side validation
  function validateTimes() {
    if (!clockIn || !clockOut) return true;
    clockOut.setCustomValidity("");
    if (clockOutError) clockOutError.classList.remove("d-block");
    if (!clockIn.value || !clockOut.value) return true;
    const inTime = new Date(clockIn.value);
    const outTime = new Date(clockOut.value);
    if (isNaN(inTime) || isNaN(outTime)) return true;
    const hours = (outTime - inTime) / 3600000;
    if (hours <= 0) {
      clockOut.setCustomValidity("Clock-out must be later than clock-in.");
      if (clockOutError) clockOutError.classList.add("d-block");
      return false;
    }
    if (hours > 16) {
      clockOut.setCustomValidity("A single log may not exceed 16 hours.");
      if (clockOutError) clockOutError.classList.add("d-block");
      return false;
    }
    return true;
  }

  function validateTasks() {
    if (!tasks) return true;
    tasks.setCustomValidity("");
    if (tasksError) tasksError.classList.remove("d-block");
    if (tasks.value.trim().length > 0 && tasks.value.trim().length < 10) {
      tasks.setCustomValidity("Please describe at least 10 characters of work.");
      if (tasksError) tasksError.classList.add("d-block");
      return false;
    }
    return true;
  }

  function validateDate() {
    if (!workDate) return true;
    workDate.setCustomValidity("");
    const min = workDate.getAttribute("min");
    const max = workDate.getAttribute("max");
    if (workDate.value && min && workDate.value < min) {
      workDate.setCustomValidity("Work date is before the placement start.");
      return false;
    }
    if (workDate.value && max && workDate.value > max) {
      workDate.setCustomValidity("Work date is after the placement end.");
      return false;
    }
    return true;
  }

  if (form) {
    ["input", "change"].forEach((evt) => {
      if (clockIn) clockIn.addEventListener(evt, validateTimes);
      if (clockOut) clockOut.addEventListener(evt, validateTimes);
      if (tasks) tasks.addEventListener(evt, validateTasks);
      if (workDate) workDate.addEventListener(evt, validateDate);
    });
    form.addEventListener("submit", function (event) {
      const okTimes = validateTimes();
      const okTasks = validateTasks();
      const okDate = validateDate();
      if (!okTimes || !okTasks || !okDate) {
        event.preventDefault();
        event.stopPropagation();
        OJT.toast("Please correct the highlighted fields.", "warning");
      }
    });
  }

  // -------------------------------------------------- Async filter table
  const wrap = document.getElementById("logsTableWrap");
  const tbody = document.getElementById("logsTableBody");
  const search = document.getElementById("logSearch");
  const statusFilter = document.getElementById("logStatusFilter");
  const countEl = document.getElementById("logsCount");

  const STATUS = ["PENDING", "APPROVED", "REJECTED"];

  function esc(value) {
    return OJT.escapeHtml(value);
  }

  function formatDate(iso) {
    if (!iso) return "";
    const d = new Date(iso + "T00:00:00");
    if (isNaN(d)) return esc(iso);
    return d.toLocaleDateString(undefined, { month: "short", day: "2-digit", year: "numeric" });
  }

  function renderRows(logs) {
    if (!tbody) return;
    if (!logs.length) {
      tbody.innerHTML =
        '<tr><td colspan="7" class="empty-state">No logs found for this filter.</td></tr>';
      return;
    }
    const html = logs
      .map((log) => {
        const status = STATUS.includes(log.status) ? log.status : "PENDING";
        const reviewed = log.status !== "PENDING";
        const action = reviewed
          ? '<span class="text-secondary small">Locked</span>'
          : '<button type="button" class="btn btn-sm btn-outline-danger js-delete-log" ' +
            'data-url="/student/api/logs/' +
            encodeURIComponent(log.id) +
            '/delete/">Delete</button>';
        return (
          "<tr data-log-id=\"" + esc(log.id) + "\" class=\"" + (reviewed ? "row-muted" : "") + "\">" +
          '<td class="text-nowrap">' + esc(formatDate(log.work_date)) + "</td>" +
          '<td class="text-nowrap small">' + esc(log.clock_in.slice(11, 16)) + " &ndash; " +
          esc(log.clock_out.slice(11, 16)) + "</td>" +
          '<td class="fw-semibold text-nowrap">' + esc(log.hours.toFixed(2)) + "h</td>" +
          '<td class="small text-truncate-cell">' + esc(log.tasks) + "</td>" +
          "<td>" + OJT.statusBadge(status) + "</td>" +
          '<td class="small text-truncate-cell text-secondary">' +
          (log.remarks ? esc(log.remarks) : "&mdash;") + "</td>" +
          '<td class="text-end">' + action + "</td>" +
          "</tr>"
        );
      })
      .join("");
    tbody.innerHTML = html;
  }

  async function refresh() {
    if (!wrap) return;
    const params = new URLSearchParams();
    if (statusFilter && statusFilter.value) params.set("status", statusFilter.value);
    if (search && search.value.trim()) params.set("q", search.value.trim());
    const url = wrap.dataset.apiUrl + (params.toString() ? "?" + params.toString() : "");
    try {
      tbody.style.opacity = "0.5";
      const data = await OJT.fetchJSON(url);
      renderRows(data.logs);
      if (countEl) countEl.textContent = data.logs.length;
    } catch (error) {
      OJT.toast("Could not load logs: " + OJT.errorMessage(error), "danger");
    } finally {
      tbody.style.opacity = "1";
    }
  }

  if (search) search.addEventListener("input", OJT.debounce(refresh, 300));
  if (statusFilter) statusFilter.addEventListener("change", refresh);

  // -------------------------------------------------- Inline delete (delegated)
  document.addEventListener("click", async function (event) {
    const button = event.target.closest(".js-delete-log");
    if (!button) return;
    if (!window.confirm("Delete this pending log? This cannot be undone.")) return;
    OJT.setLoading(button, true, "Deleting...");
    try {
      await OJT.fetchJSON(button.dataset.url, { method: "DELETE" });
      const row = button.closest("tr");
      if (row) row.remove();
      if (countEl) countEl.textContent = Math.max(0, Number(countEl.textContent || 1) - 1);
      OJT.toast("Log deleted.", "success");
    } catch (error) {
      OJT.setLoading(button, false);
      OJT.toast(OJT.errorMessage(error), "danger");
    }
  });
})();
