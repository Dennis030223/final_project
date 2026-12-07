/* Advisor submission grading: fetch detail into modal, async grade, inline update. */
(function () {
  "use strict";

  const modalEl = document.getElementById("gradeSubmissionModal");
  if (!modalEl) return;
  const modal = window.bootstrap ? new window.bootstrap.Modal(modalEl) : null;

  const form = document.getElementById("gradeForm");
  const action = document.getElementById("gmAction");
  const scoreInput = document.getElementById("gmScoreInput");
  const feedbackInput = document.getElementById("gmFeedbackInput");
  const scoreError = document.getElementById("gmScoreError");
  const feedbackError = document.getElementById("gmFeedbackError");
  const errorBox = document.getElementById("gradeError");
  const submitBtn = document.getElementById("gmSubmit");

  let activeRow = null;
  let gradeUrl = null;

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value === null || value === undefined || value === "" ? "\u2014" : value;
  }

  function clearErrors() {
    if (errorBox) {
      errorBox.classList.add("d-none");
      errorBox.textContent = "";
    }
    if (scoreInput) scoreInput.classList.remove("is-invalid");
    if (feedbackInput) feedbackInput.classList.remove("is-invalid");
    if (scoreError) scoreError.classList.remove("d-block");
    if (feedbackError) feedbackError.classList.remove("d-block");
  }

  function validate() {
    clearErrors();
    let ok = true;
    const decision = action ? action.value : "approve";
    if (decision === "approve") {
      const score = Number(scoreInput ? scoreInput.value : "");
      if (!isFinite(score) || score < 0 || score > 100 || (scoreInput && scoreInput.value === "")) {
        if (scoreInput) scoreInput.classList.add("is-invalid");
        if (scoreError) scoreError.classList.add("d-block");
        ok = false;
      }
    }
    if (decision === "reject" && (!feedbackInput || !feedbackInput.value.trim())) {
      if (feedbackInput) feedbackInput.classList.add("is-invalid");
      if (feedbackError) feedbackError.classList.add("d-block");
      ok = false;
    }
    return ok;
  }

  document.addEventListener("click", async function (event) {
    const button = event.target.closest(".js-grade-submission");
    if (!button) return;
    activeRow = button.closest("tr");
    gradeUrl = button.dataset.gradeUrl || null;
    clearErrors();
    try {
      const data = await OJT.fetchJSON(button.dataset.detailUrl);
      const sub = data.submission;
      setText("gmStudent", sub.student_number + " \u2014 " + sub.student_name);
      setText("gmTitle", sub.title);
      setText(
        "gmKind",
        sub.kind_label + (sub.week_number ? " \u00b7 Week " + sub.week_number : "")
      );
      const statusEl = document.getElementById("gmStatus");
      if (statusEl) statusEl.innerHTML = OJT.statusBadge(sub.status);
      setText("gmScore", sub.score === null ? "Not graded" : sub.score.toFixed(2));
      setText("gmFeedback", sub.feedback || "No feedback yet.");
      const download = document.getElementById("gmDownload");
      if (download) download.href = sub.download_url;

      if (form) form.reset();
      const canReview = sub.can_review && gradeUrl;
      if (form) form.classList.toggle("d-none", !canReview);
      if (submitBtn) submitBtn.classList.toggle("d-none", !canReview);
      if (action) action.value = "approve";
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

  if (action) {
    action.addEventListener("change", clearErrors);
  }

  if (form) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      if (!gradeUrl) return;
      if (!validate()) return;
      OJT.setLoading(submitBtn, true, "Saving...");
      try {
        const decision = action.value;
        const payload = {
          action: decision,
          score: decision === "approve" ? Number(scoreInput.value) : null,
          feedback: feedbackInput ? feedbackInput.value.trim() : "",
        };
        const data = await OJT.fetchJSON(gradeUrl, { method: "POST", body: payload });
        const sub = data.submission;

        if (activeRow) {
          const statusCell = activeRow.querySelector(".js-sub-status");
          if (statusCell) statusCell.innerHTML = OJT.statusBadge(sub.status);
          const scoreCell = activeRow.querySelector(".js-sub-score");
          if (scoreCell) {
            scoreCell.textContent = sub.score === null ? "\u2014" : Number(sub.score).toFixed(2);
          }
          const feedbackCell = activeRow.querySelector(".js-sub-feedback");
          if (feedbackCell) feedbackCell.textContent = sub.feedback || "\u2014";
          const actionCell = activeRow.querySelector(".js-sub-action");
          if (actionCell) {
            actionCell.innerHTML =
              '<button type="button" class="btn btn-sm btn-outline-primary js-grade-submission" ' +
              'data-detail-url="/submissions/' + encodeURIComponent(sub.id) + '/detail/" data-grade-url="">View</button>';
          }
        }

        OJT.toast(
          "Submission " + (sub.status === "APPROVED" ? "approved and graded" : "rejected") + ".",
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
