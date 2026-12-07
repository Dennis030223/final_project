/* Student submissions: PDF client validation, async detail modal, inline delete. */
(function () {
  "use strict";

  const form = document.getElementById("submissionForm");
  const fileInput = document.getElementById("id_file");
  const fileError = document.getElementById("fileError");
  const kindSelect = document.getElementById("id_kind");
  const weekInput = document.getElementById("id_week_number");
  const STATUS = ["PENDING", "APPROVED", "REJECTED"];

  function maxSize() {
    return Number((form && form.dataset.maxSize) || 5 * 1024 * 1024);
  }

  function validateFile() {
    if (!fileInput) return true;
    fileInput.setCustomValidity("");
    if (fileError) fileError.classList.remove("d-block");
    const file = fileInput.files && fileInput.files[0];
    if (!file) return true;
    const isPdf =
      /\.pdf$/i.test(file.name) ||
      file.type === "application/pdf";
    if (!isPdf) {
      fileInput.setCustomValidity("Only PDF files are accepted.");
      if (fileError) fileError.classList.add("d-block");
      return false;
    }
    if (file.size > maxSize()) {
      fileInput.setCustomValidity("File exceeds the 5 MB limit.");
      if (fileError) fileError.classList.add("d-block");
      return false;
    }
    return true;
  }

  function toggleWeekField() {
    if (!kindSelect || !weekInput) return;
    const isMilestone = kindSelect.value === "MILESTONE";
    weekInput.disabled = isMilestone;
    if (isMilestone) {
      weekInput.value = "";
    }
    const wrapper = weekInput.closest(".mb-3");
    if (wrapper) wrapper.style.opacity = isMilestone ? "0.55" : "1";
  }

  if (fileInput) fileInput.addEventListener("change", validateFile);
  if (kindSelect) {
    kindSelect.addEventListener("change", toggleWeekField);
    toggleWeekField();
  }
  if (form) {
    form.addEventListener("submit", function (event) {
      if (!validateFile()) {
        event.preventDefault();
        event.stopPropagation();
        OJT.toast("Please upload a valid PDF file no larger than 5 MB.", "warning");
      }
    });
  }

  // -------------------------------------------------- Detail modal
  const modalEl = document.getElementById("submissionModal");
  const modal = modalEl && window.bootstrap ? new window.bootstrap.Modal(modalEl) : null;

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value === null || value === undefined || value === "" ? "\u2014" : value;
  }

  document.addEventListener("click", async function (event) {
    const button = event.target.closest(".js-view-submission");
    if (!button) return;
    const errorBox = document.getElementById("submissionModalError");
    if (errorBox) errorBox.classList.add("d-none");
    try {
      const data = await OJT.fetchJSON(button.dataset.detailUrl);
      const sub = data.submission;
      setText("mdTitle", sub.title);
      setText(
        "mdKind",
        sub.kind_label + (sub.week_number ? " \u00b7 Week " + sub.week_number : "")
      );
      const statusEl = document.getElementById("mdStatus");
      if (statusEl) {
        const status = STATUS.includes(sub.status) ? sub.status : "PENDING";
        statusEl.innerHTML = OJT.statusBadge(status);
      }
      setText("mdScore", sub.score === null ? "Not graded" : sub.score.toFixed(2));
      setText("mdSubmitted", sub.submitted_at);
      setText("mdReviewedBy", sub.reviewed_by || "Pending review");
      setText("mdFeedback", sub.feedback || "No feedback yet.");
      const download = document.getElementById("mdDownload");
      if (download) download.href = sub.download_url;
      if (modal) modal.show();
    } catch (error) {
      if (errorBox) {
        errorBox.textContent = OJT.errorMessage(error);
        errorBox.classList.remove("d-none");
      }
      if (modal) modal.show();
      else OJT.toast(OJT.errorMessage(error), "danger");
    }
  });

  // -------------------------------------------------- Inline delete
  document.addEventListener("click", async function (event) {
    const button = event.target.closest(".js-delete-submission");
    if (!button) return;
    if (!window.confirm("Delete this pending submission and its file?")) return;
    OJT.setLoading(button, true, "Deleting...");
    try {
      await OJT.fetchJSON(button.dataset.url, { method: "DELETE" });
      const row = button.closest("tr");
      if (row) row.remove();
      OJT.toast("Submission deleted.", "success");
    } catch (error) {
      OJT.setLoading(button, false);
      OJT.toast(OJT.errorMessage(error), "danger");
    }
  });
})();
