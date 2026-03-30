/**
 * Baby Factory UI — static SPA; API is same-origin /api/*.
 * FUTURE_SCALING: Replace with React/Vite build; add auth headers; WebSocket for live inventory.
 */
const API = "/api";

let productMap = {};
let charts = { production: null, sales: null, inventory: null };

function el(id) {
  return document.getElementById(id);
}

async function api(path, opts = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = { detail: text };
  }
  if (!res.ok) {
    const msg = data?.detail ?? res.statusText;
    const detail = typeof msg === "string" ? msg : JSON.stringify(msg);
    throw new Error(detail);
  }
  return data;
}

function flash(msg, type = "ok") {
  const box = el("flash");
  box.innerHTML = `<div class="msg ${type}">${escapeHtml(msg)}</div>`;
  setTimeout(() => {
    box.innerHTML = "";
  }, 5000);
}

function escapeHtml(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

function showView(name) {
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  const section = el(`view-${name}`);
  if (section) section.classList.remove("hidden");
  document.querySelectorAll("#nav button").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === name);
  });
  if (name === "analytics") refreshAnalytics();
  if (name === "dashboard") refreshDashboard();
}

async function refreshProducts() {
  const products = await api("/products");
  productMap = Object.fromEntries(products.map((p) => [p.id, p]));
  const opts = products.map((p) => `<option value="${p.id}">${escapeHtml(p.sku)} — ${escapeHtml(p.name)}</option>`).join("");
  ["adjust-product", "batch-product", "sale-product"].forEach((id) => {
    const s = el(id);
    if (s) s.innerHTML = opts || '<option value="">No products yet</option>';
  });
  const tbody = el("table-products");
  tbody.innerHTML = products
    .map(
      (p) =>
        `<tr><td>${p.id}</td><td>${escapeHtml(p.sku)}</td><td>${escapeHtml(p.name)}</td><td>${escapeHtml(p.unit)}</td></tr>`
    )
    .join("");
}

function productLabel(id) {
  const p = productMap[id];
  return p ? `${p.sku}` : `#${id}`;
}

async function refreshDashboard() {
  const s = await api("/analytics/summary");
  el("summary-metrics").innerHTML = `
    <div class="metric"><div class="value">${s.total_production_units}</div><div class="label">Production (units)</div></div>
    <div class="metric"><div class="value">${s.total_sales_units}</div><div class="label">Sales (units)</div></div>
    <div class="metric"><div class="value">${Number(s.total_revenue).toFixed(2)}</div><div class="label">Revenue</div></div>
    <div class="metric"><div class="value">${s.products_count}</div><div class="label">Products</div></div>
  `;
}

async function refreshInventory() {
  const balances = await api("/inventory/balances");
  el("table-balances").innerHTML = balances
    .map((b) => `<tr><td>${b.product_id} ${escapeHtml(productLabel(b.product_id))}</td><td>${b.quantity}</td></tr>`)
    .join("");
  const movements = await api("/inventory/movements?limit=50");
  el("table-movements").innerHTML = movements
    .map(
      (m) =>
        `<tr><td>${new Date(m.created_at).toLocaleString()}</td><td>${m.product_id} ${escapeHtml(
          productLabel(m.product_id)
        )}</td><td>${m.quantity_delta > 0 ? "+" : ""}${m.quantity_delta}</td><td>${escapeHtml(m.movement_type)}</td></tr>`
    )
    .join("");
}

async function refreshProduction() {
  const batches = await api("/production/batches");
  el("table-batches").innerHTML = batches
    .map(
      (b) =>
        `<tr><td>${new Date(b.completed_at).toLocaleString()}</td><td>${b.product_id} ${escapeHtml(
          productLabel(b.product_id)
        )}</td><td>${b.quantity_produced}</td><td>${escapeHtml(b.batch_code || "—")}</td></tr>`
    )
    .join("");
}

async function refreshSales() {
  const sales = await api("/sales");
  el("table-sales").innerHTML = sales
    .map(
      (s) =>
        `<tr><td>${new Date(s.sold_at).toLocaleString()}</td><td>${s.product_id} ${escapeHtml(
          productLabel(s.product_id)
        )}</td><td>${s.quantity}</td><td>${Number(s.total_revenue).toFixed(2)}</td></tr>`
    )
    .join("");
}

function destroyChart(key) {
  if (charts[key]) {
    charts[key].destroy();
    charts[key] = null;
  }
}

async function refreshAnalytics() {
  const prod = await api("/analytics/production-volume");
  const grain = el("sales-grain").value;
  const sales = await api(`/analytics/sales-trends?grain=${encodeURIComponent(grain)}`);
  const inv = await api("/analytics/inventory-changes");

  const common = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { labels: { color: "#e8edf4" } } },
    scales: {
      x: { ticks: { color: "#8b9cb3" }, grid: { color: "#2d3a4d" } },
      y: { ticks: { color: "#8b9cb3" }, grid: { color: "#2d3a4d" } },
    },
  };

  destroyChart("production");
  charts.production = new Chart(el("chart-production"), {
    type: "bar",
    data: {
      labels: prod.map((p) => p.period),
      datasets: [{ label: "Units", data: prod.map((p) => p.units), backgroundColor: "#5b9fd4" }],
    },
    options: common,
  });

  destroyChart("sales");
  charts.sales = new Chart(el("chart-sales"), {
    type: "line",
    data: {
      labels: sales.map((p) => p.period),
      datasets: [
        {
          label: "Units",
          data: sales.map((p) => p.units),
          borderColor: "#6bcf7f",
          tension: 0.2,
          yAxisID: "y",
        },
        {
          label: "Revenue",
          data: sales.map((p) => Number(p.revenue)),
          borderColor: "#e6b84d",
          tension: 0.2,
          yAxisID: "y1",
        },
      ],
    },
    options: {
      ...common,
      scales: {
        x: common.scales.x,
        y: common.scales.y,
        y1: {
          position: "right",
          ticks: { color: "#8b9cb3" },
          grid: { drawOnChartArea: false },
        },
      },
    },
  });

  destroyChart("inventory");
  charts.inventory = new Chart(el("chart-inventory"), {
    type: "bar",
    data: {
      labels: inv.map((p) => p.period),
      datasets: [{ label: "Net Δ", data: inv.map((p) => p.net_change), backgroundColor: "#8b9cb3" }],
    },
    options: common,
  });
}

document.getElementById("nav").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-view]");
  if (!btn) return;
  const v = btn.dataset.view;
  showView(v);
  if (v === "inventory") refreshInventory();
  if (v === "production") refreshProduction();
  if (v === "sales") refreshSales();
  if (v === "products") refreshProducts();
});

el("form-product").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    await api("/products", {
      method: "POST",
      body: JSON.stringify({
        sku: fd.get("sku"),
        name: fd.get("name"),
        unit: fd.get("unit") || "pcs",
        description: fd.get("description") || null,
      }),
    });
    e.target.reset();
    flash("Product created");
    await refreshProducts();
  } catch (err) {
    flash(err.message, "error");
  }
});

el("form-adjust").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    await api("/inventory/adjustments", {
      method: "POST",
      body: JSON.stringify({
        product_id: Number(fd.get("product_id")),
        quantity_delta: Number(fd.get("quantity_delta")),
        note: fd.get("note") || null,
      }),
    });
    e.target.reset();
    flash("Adjustment recorded");
    await refreshInventory();
    await refreshDashboard();
  } catch (err) {
    flash(err.message, "error");
  }
});

el("form-batch").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    await api("/production/batches", {
      method: "POST",
      body: JSON.stringify({
        product_id: Number(fd.get("product_id")),
        quantity_produced: Number(fd.get("quantity_produced")),
        batch_code: fd.get("batch_code") || null,
        notes: fd.get("notes") || null,
      }),
    });
    e.target.reset();
    flash("Batch recorded");
    await refreshProduction();
    await refreshInventory();
    await refreshDashboard();
  } catch (err) {
    flash(err.message, "error");
  }
});

el("form-sale").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    await api("/sales", {
      method: "POST",
      body: JSON.stringify({
        product_id: Number(fd.get("product_id")),
        quantity: Number(fd.get("quantity")),
        unit_price: fd.get("unit_price"),
        order_ref: fd.get("order_ref") || null,
      }),
    });
    e.target.reset();
    flash("Sale recorded");
    await refreshSales();
    await refreshInventory();
    await refreshDashboard();
  } catch (err) {
    flash(err.message, "error");
  }
});

el("sales-grain").addEventListener("change", () => refreshAnalytics());

(async function init() {
  try {
    await refreshProducts();
    await refreshDashboard();
  } catch (e) {
    flash("Could not reach API. Start the backend (see README). " + e.message, "error");
  }
})();
