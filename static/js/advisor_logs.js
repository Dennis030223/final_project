/* Advisor log reviews: async approve/reject from a modal, inline row update. */
(function () {
  "use strict";

  const modalEl = document.getElementById("reviewLogModal");
  if (!modalEl) return;
  const modal = window.bootstrap ? new window.bootstrap.Modal(modalEl) : null;
  const form = document.getElementById("reviewLogForm");
  const action = document.getElementById("rlAction");
  const remarks = document.getElementById("rlRemarks");
  const remarksError = document.getElementById("rlRemarksError");
  const errorBox = document.getElementById("reviewLogError");
  const submitBtn = document.getElementById("rlSubmit");
  let activeRow = null;
  let reviewUrl = null;

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value || "\u2014";
  }

  function hideError() {
    if (errorBox) {
      errorBox.classList.add("d-none");
      errorBox.textContent = "";
    }
    if (remarksError) remarksError.classList.remove("d-block");
    if (remarks) remarks.classList.remove("is-invalid");
  }

  function validate() {
    if (action && action.value === "reject" && (!remarks || !remarks.value.trim())) {
      if (remarksError) remarksError.classList.add("d-block");
      if (remarks) remarks.classList.add("is-invalid");
      return false;
    }
    return true;
  }

  document.addEventListener("click", function (event) {
    const button = event.target.closest(".js-review-log");
    if (!button) return;
    activeRow = button.closest("tr");
    reviewUrl = button.dataset.reviewUrl;
    setText("rlStudent", button.dataset.student);
    setText("rlName", button.dataset.name);
    setText("rlDate", button.dataset.date);
    setText("rlHours", button.dataset.hours + " hours");
    setText("rlTasks", button.dataset.tasks);
    if (form) form.reset();
    if (action) action.value = "approve";
    hideError();
    if (modal) modal.show();
  });

  if (action) {
    action.addEventListener("change", function () {
      hideError();
    });
  }

  if (form) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      hideError();
      if (!validate()) return;
      if (!reviewUrl) return;
      OJT.setLoading(submitBtn, true, "Saving...");
      try {
        const data = await OJT.fetchJSON(reviewUrl, {
          method: "POST",
          body: {
            action: action ? action.value : "approve",
            remarks: remarks ? remarks.value.trim() : "",
          },
        });
        const log = data.log;
        if (activeRow) {
          const statusCell = activeRow.querySelector(".js-log-status");
          if (statusCell) statusCell.innerHTML = OJT.statusBadge(log.status);
          const remarksCell = activeRow.querySelector(".js-log-remarks");
          if (remarksCell) remarksCell.textContent = log.remarks || "\u2014";
          const actionCell = activeRow.querySelector(".js-log-action");
          if (actionCell) {
            actionCell.innerHTML =
              '<span class="small text-secondary">' +
              OJT.escapeHtml(log.reviewed_by || "Reviewed") +
              "</span>";
          }
          activeRow.classList.add("row-muted");
        }
        OJT.toast(
          "Log " + (log.status === "APPROVED" ? "approved" : "rejected") + " successfully.",
          "success"
        );
        if (modal) modal.hide();
      } catch (error) {
        if (errorBox) {
          errorBox.textContent = OJT.errorMessage(error);
          errorBox.classList.remove("d-none");
        } else {
          OJT.toast(OJT.errorMessage(error), "danger");
        }
      } finally {
        OJT.setLoading(submitBtn, false);
      }
    });
  }
})();
