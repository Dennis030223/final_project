/* -------------------------------------------------------------------------
 * OJT Manager - shared frontend utilities
 * ---------------------------------------------------------------------- */
(function () {
  "use strict";

  const OJT = {};

  OJT.getCookie = function (name) {
    const match = document.cookie.match(
      new RegExp("(^|;\\s*)" + name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "=([^;]*)")
    );
    return match ? decodeURIComponent(match[2]) : "";
  };

  OJT.csrfToken = function () {
    return OJT.getCookie("csrftoken");
  };

  OJT.escapeHtml = function (value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  };

  OJT.fetchJSON = async function (url, options) {
    const opts = Object.assign(
      {
        method: "GET",
        credentials: "same-origin",
        headers: {},
      },
      options || {}
    );
    opts.headers = Object.assign(
      {
        Accept: "application/json",
        "X-Requested-With": "XMLHttpRequest",
      },
      opts.headers || {}
    );

    const method = (opts.method || "GET").toUpperCase();
    if (opts.body !== undefined && opts.body !== null) {
      const isForm = typeof FormData !== "undefined" && opts.body instanceof FormData;
      if (!isForm && typeof opts.body !== "string") {
        opts.headers["Content-Type"] = "application/json";
        opts.body = JSON.stringify(opts.body);
      }
    }
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
      const token = OJT.csrfToken();
      if (token) opts.headers["X-CSRFToken"] = token;
    }

    const response = await fetch(url, opts);
    const contentType = response.headers.get("content-type") || "";
    let data = null;
    if (contentType.includes("application/json")) {
      data = await response.json().catch(() => null);
    }
    if (!response.ok) {
      const message =
        (data && (data.error || data.detail)) ||
        "Request failed with status " + response.status + ".";
      const error = new Error(message);
      error.status = response.status;
      error.data = data;
      throw error;
    }
    return data;
  };

  OJT.toast = function (message, type) {
    let stack = document.getElementById("toastStack");
    if (!stack) {
      stack = document.createElement("div");
      stack.id = "toastStack";
      stack.className = "toast-stack";
      document.body.appendChild(stack);
    }
    const alert = document.createElement("div");
    alert.className =
      "alert alert-" + (type || "success") + " alert-dismissible shadow-sm mb-2";
    alert.setAttribute("role", "alert");
    const text = document.createElement("span");
    text.textContent = message;
    alert.appendChild(text);
    const close = document.createElement("button");
    close.type = "button";
    close.className = "btn-close";
    close.setAttribute("data-bs-dismiss", "alert");
    close.setAttribute("aria-label", "Close");
    alert.appendChild(close);
    stack.appendChild(alert);
    window.setTimeout(() => {
      if (alert.parentNode) alert.parentNode.removeChild(alert);
    }, 5000);
  };

  OJT.errorMessage = function (error) {
    if (!error) return "Something went wrong.";
    if (error.data && error.data.errors) {
      const parts = [];
      Object.keys(error.data.errors).forEach((field) => {
        (error.data.errors[field] || []).forEach((item) => {
          parts.push(item.message || String(item));
        });
      });
      if (parts.length) return parts.join(" ");
    }
    return error.message || "Something went wrong.";
  };

  OJT.debounce = function (fn, wait) {
    let timer = null;
    return function () {
      const args = arguments;
      const context = this;
      window.clearTimeout(timer);
      timer = window.setTimeout(function () {
        fn.apply(context, args);
      }, wait || 250);
    };
  };

  OJT.statusBadge = function (status) {
    const safe = OJT.escapeHtml(status);
    return (
      '<span class="badge-status badge-' + safe + '">' + OJT.escapeHtml(status) + "</span>"
    );
  };

  OJT.riskBadge = function (risk, label) {
    const safe = OJT.escapeHtml((risk || "").toLowerCase());
    return (
      '<span class="badge-status badge-risk-' +
      safe +
      '">' +
      OJT.escapeHtml(label || risk || "") +
      "</span>"
    );
  };

  OJT.setLoading = function (button, loading, text) {
    if (!button) return;
    if (loading) {
      button.dataset.originalHtml = button.innerHTML;
      button.disabled = true;
      button.innerHTML =
        '<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span>' +
        OJT.escapeHtml(text || "Working...");
    } else {
      button.disabled = false;
      if (button.dataset.originalHtml) {
        button.innerHTML = button.dataset.originalHtml;
        delete button.dataset.originalHtml;
      }
    }
  };

  OJT.formatNumber = function (value, digits) {
    const number = Number(value);
    if (!isFinite(number)) return "0";
    return number.toLocaleString(undefined, {
      minimumFractionDigits: digits || 0,
      maximumFractionDigits: digits || 0,
    });
  };

  OJT.setProgress = function (barEl, percent) {
    if (!barEl) return;
    const safe = Math.max(0, Math.min(100, Number(percent) || 0));
    barEl.style.width = safe + "%";
    barEl.setAttribute("aria-valuenow", String(safe));
    barEl.textContent = safe.toFixed(1) + "%";
  };

  window.OJT = OJT;
})();
