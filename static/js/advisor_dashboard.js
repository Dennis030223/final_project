/* Advisor dashboard: async JSON -> per-student bars + risk doughnut. */
(function () {
  "use strict";

  const root = document.getElementById("advisorDashboard");
  if (!root) return;
  const apiUrl = root.dataset.apiUrl;
  let hoursChart = null;
  let riskChart = null;

  const RISK_COLORS = { low: "#22c55e", medium: "#f59e0b", high: "#dc2626" };

  function renderHours(students) {
    const canvas = document.getElementById("advisorHoursChart");
    if (!canvas || typeof Chart === "undefined") return;
    const data = {
      labels: students.labels,
      datasets: [
        {
          label: "Approved hours",
          data: students.approved,
          backgroundColor: "#14958b",
          borderRadius: 6,
          maxBarThickness: 38,
        },
        {
          label: "Pending hours",
          data: students.pending,
          backgroundColor: "#f59e0b",
          borderRadius: 6,
          maxBarThickness: 38,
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
          y: { beginAtZero: true, title: { display: true, text: "Hours" } },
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
    if (hoursChart) {
      hoursChart.data = data;
      hoursChart.update();
    } else {
      hoursChart = new Chart(canvas.getContext("2d"), config);
    }
  }

  function renderRisk(risk) {
    const canvas = document.getElementById("advisorRiskChart");
    if (!canvas || typeof Chart === "undefined") return;
    const data = {
      labels: ["Low", "Medium", "High"],
      datasets: [
        {
          data: [risk.low, risk.medium, risk.high],
          backgroundColor: [RISK_COLORS.low, RISK_COLORS.medium, RISK_COLORS.high],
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
        cutout: "62%",
        plugins: {
          legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 10 } },
        },
      },
    };
    if (riskChart) {
      riskChart.data = data;
      riskChart.update();
    } else {
      riskChart = new Chart(canvas.getContext("2d"), config);
    }
    const highEl = document.getElementById("highRiskCount");
    if (highEl) highEl.textContent = risk.high;
  }

  async function load() {
    try {
      const data = await OJT.fetchJSON(apiUrl);
      renderHours(data.students);
      renderRisk(data.risk);
    } catch (error) {
      OJT.toast("Could not refresh dashboard: " + OJT.errorMessage(error), "danger");
    }
  }

  load();
})();
