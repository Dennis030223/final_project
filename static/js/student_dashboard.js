/* Student dashboard: async JSON -> Chart.js visualisations + live progress. */
(function () {
  "use strict";

  const root = document.getElementById("studentDashboard");
  if (!root) return;

  const apiUrl = root.dataset.apiUrl;
  let donutChart = null;
  let weeklyChart = null;

  const COLORS = {
    approved: "#14958b",
    pending: "#f59e0b",
    rejected: "#dc2626",
    remaining: "#e2e8f0",
  };

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function applyProgress(progress) {
    OJT.setProgress(document.getElementById("overallProgressBar"), progress.percent);
    setText("approvedHoursText", OJT.formatNumber(progress.approved, 1));
    setText("expectedHoursText", OJT.formatNumber(progress.expected, 1));
    setText("remainingHoursText", OJT.formatNumber(progress.remaining, 1));
    setText("approvedStat", OJT.formatNumber(progress.approved, 1) + "h");
    setText("pendingStat", OJT.formatNumber(progress.pending, 1) + "h");
    setText("rejectedStat", OJT.formatNumber(progress.rejected, 1) + "h");
    setText("remainingStat", OJT.formatNumber(progress.remaining, 1) + "h");
  }

  function applyRisk(risk) {
    const badge = document.getElementById("riskBadge");
    if (badge) {
      badge.className = "badge-status badge-risk-" + String(risk || "").toLowerCase();
      badge.textContent = (risk || "").charAt(0).toUpperCase() + (risk || "").slice(1);
    }
    setText("riskText", (risk || "").charAt(0).toUpperCase() + (risk || "").slice(1));
  }

  function renderDonut(progress) {
    const canvas = document.getElementById("hoursDonut");
    if (!canvas || typeof Chart === "undefined") return;
    const data = {
      labels: ["Approved", "Pending", "Rejected", "Remaining"],
      datasets: [
        {
          data: [
            progress.approved,
            progress.pending,
            progress.rejected,
            progress.remaining,
          ],
          backgroundColor: [COLORS.approved, COLORS.pending, COLORS.rejected, COLORS.remaining],
          borderWidth: 0,
          hoverOffset: 6,
        },
      ],
    };
    const config = {
      type: "doughnut",
      data: data,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "66%",
        plugins: {
          legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 10 } },
          tooltip: {
            callbacks: {
              label: function (context) {
                return context.label + ": " + OJT.formatNumber(context.raw, 1) + " h";
              },
            },
          },
        },
      },
    };
    if (donutChart) {
      donutChart.data = data;
      donutChart.update();
    } else {
      donutChart = new Chart(canvas.getContext("2d"), config);
    }
  }

  function renderWeekly(weekly) {
    const canvas = document.getElementById("weeklyChart");
    if (!canvas || typeof Chart === "undefined") return;
    const data = {
      labels: weekly.labels,
      datasets: [
        {
          label: "Approved hours",
          data: weekly.approved,
          backgroundColor: COLORS.approved,
          borderRadius: 6,
          maxBarThickness: 34,
        },
        {
          label: "Pending hours",
          data: weekly.pending,
          backgroundColor: COLORS.pending,
          borderRadius: 6,
          maxBarThickness: 34,
        },
      ],
    };
    const config = {
      type: "bar",
      data: data,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: {
          x: { grid: { display: false } },
          y: {
            beginAtZero: true,
            title: { display: true, text: "Hours" },
            ticks: { precision: 0 },
          },
        },
        plugins: {
          legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 10 } },
          tooltip: {
            callbacks: {
              label: function (context) {
                return context.dataset.label + ": " + OJT.formatNumber(context.raw, 1) + " h";
              },
            },
          },
        },
      },
    };
    if (weeklyChart) {
      weeklyChart.data = data;
      weeklyChart.update();
    } else {
      weeklyChart = new Chart(canvas.getContext("2d"), config);
    }
  }

  async function load() {
    try {
      const data = await OJT.fetchJSON(apiUrl);
      applyProgress(data.progress);
      applyRisk(data.risk);
      renderDonut(data.progress);
      renderWeekly(data.weekly);
      setText("pendingLogCount", data.log_counts.pending);
    } catch (error) {
      OJT.toast("Dashboard data could not be refreshed: " + OJT.errorMessage(error), "danger");
    }
  }

  load();
})();
