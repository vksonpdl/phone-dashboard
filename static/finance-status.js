(() => {
  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") || "" : "";
  }

  async function financeFetch(url, options = {}) {
    const opts = { ...options };
    const method = (opts.method || "GET").toUpperCase();
    if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
      const headers = new Headers(opts.headers || {});
      const token = getCsrfToken();
      if (token && !headers.has("X-CSRFToken")) {
        headers.set("X-CSRFToken", token);
      }
      opts.headers = headers;
    }
    const res = await fetch(url, opts);
    if (res.status === 401) {
      window.location.href = `/login?next=${encodeURIComponent(window.location.pathname + window.location.search)}`;
      throw new Error("Authentication required");
    }
    return res;
  }

  const state = {
    items: [],
    months: [],
    selectedMonth: null,
    chartRange: "1y",
    sort: {
      fund: { col: null, dir: "desc" },
      asset: { col: null, dir: "desc" },
    },
    lookups: { typeOfFund: [], assetClassType: [] },
    lookupsLoaded: false,
    activeMappings: [],
    allMappings: [],
    mappingsLoaded: false,
    updaterPeriod: null,
    updaterRecords: [],
    editingRecordId: null,
    prompts: [],
    editingPromptId: null,
  };

  const FUND_COLORS = {
    Savings: "#3b82f6",
    "Emergency Fund": "#10b981",
    Kuri: "#f59e0b",
    Investment: "#8b5cf6",
    Debt: "#ef4444",
    "Retirement Fund": "#06b6d4",
    Fixed: "#06b6d4",
  };
  const FALLBACK_COLORS = ["#ec4899", "#84cc16", "#f97316", "#14b8a6", "#6366f1"];

  function getFundColor(name, idx = 0) {
    return FUND_COLORS[name] || FALLBACK_COLORS[idx % FALLBACK_COLORS.length];
  }

  const themeToggleBtn = document.getElementById("theme-toggle-btn");
  const tabButtons = document.querySelectorAll(".tab-btn");
  const tabPanels = document.querySelectorAll(".tab-panel");
  const monthSelect = document.getElementById("month-select");
  const refreshBtn = document.getElementById("refresh-summary-btn");
  const summaryBanner = document.getElementById("summary-banner");
  const summaryCards = document.getElementById("summary-cards");
  const fundSummaryBody = document.getElementById("fund-summary-body");
  const fundSummaryFoot = document.getElementById("fund-summary-foot");
  const lineItemsBody = document.getElementById("line-items-body");
  const lineItemsFoot = document.getElementById("line-items-foot");
  const chartAllocationEl = document.getElementById("chart-allocation");
  const chartAllocationReadout = document.getElementById("chart-allocation-readout");
  const chartAllocationNote = document.getElementById("chart-allocation-note");
  const chartAssetAllocationEl = document.getElementById("chart-asset-allocation");
  const chartAssetAllocationReadout = document.getElementById("chart-asset-allocation-readout");
  const chartAssetAllocationNote = document.getElementById("chart-asset-allocation-note");
  const chartTrendEl = document.getElementById("chart-trend");
  const chartTrendReadout = document.getElementById("chart-trend-readout");
  const chartRangeSelect = document.getElementById("chart-range-select");

  const addStatusBanner = document.getElementById("add-status-banner");
  const updaterPeriodSelect = document.getElementById("updater-period-select");
  const updaterRefreshBtn = document.getElementById("updater-refresh-btn");
  const updaterAllowedMappings = document.getElementById("updater-allowed-mappings");
  const updaterAddEmptyMsg = document.getElementById("updater-add-empty-msg");
  const updaterAddForm = document.getElementById("updater-add-form");
  const updaterAddFund = document.getElementById("updater-add-fund");
  const updaterAddAsset = document.getElementById("updater-add-asset");
  const updaterAddStatus = document.getElementById("updater-add-status");
  const updaterAddSubmit = document.getElementById("updater-add-submit");
  const updaterRecordsBody = document.getElementById("updater-records-body");
  const configRefreshBtn = document.getElementById("config-refresh-btn");
  const configStatusBanner = document.getElementById("config-status-banner");
  const configAddForm = document.getElementById("config-add-form");
  const configAssetName = document.getElementById("config-asset-name");
  const configFundCheckboxes = document.getElementById("config-fund-checkboxes");
  const configMappingsBody = document.getElementById("config-mappings-body");
  const promptsRefreshBtn = document.getElementById("prompts-refresh-btn");
  const promptsStatusBanner = document.getElementById("prompts-status-banner");
  const promptsAddForm = document.getElementById("prompts-add-form");
  const promptsAddTitle = document.getElementById("prompts-add-title");
  const promptsAddText = document.getElementById("prompts-add-text");
  const promptsListEl = document.getElementById("prompts-list");
  const confirmModal = document.getElementById("updater-confirm-modal");
  const confirmTitleEl = document.getElementById("updater-confirm-title");
  const confirmMessageEl = document.getElementById("updater-confirm-message");
  const confirmOkBtn = document.getElementById("updater-confirm-btn");
  const confirmCancelBtn = document.getElementById("updater-cancel-btn");

  function requestConfirmation({ title, message, confirmText = "Confirm", confirmClass = "btn btn-primary" }) {
    return new Promise((resolve) => {
      confirmTitleEl.textContent = title;
      confirmMessageEl.textContent = message;
      confirmOkBtn.textContent = confirmText;
      confirmOkBtn.className = confirmClass;
      confirmModal.classList.remove("hidden");

      const cleanup = (result) => {
        confirmModal.classList.add("hidden");
        confirmOkBtn.removeEventListener("click", onConfirm);
        confirmCancelBtn.removeEventListener("click", onCancel);
        confirmModal.removeEventListener("click", onBackdrop);
        document.removeEventListener("keydown", onKeydown);
        resolve(result);
      };

      const onConfirm = () => cleanup(true);
      const onCancel = () => cleanup(false);
      const onBackdrop = (e) => {
        if (e.target === confirmModal) cleanup(false);
      };
      const onKeydown = (e) => {
        if (e.key === "Escape") cleanup(false);
      };

      confirmOkBtn.addEventListener("click", onConfirm);
      confirmCancelBtn.addEventListener("click", onCancel);
      confirmModal.addEventListener("click", onBackdrop);
      document.addEventListener("keydown", onKeydown);
      confirmOkBtn.focus();
    });
  }

  function fmtCurrency(num) {
    if (num === null || num === undefined || Number.isNaN(num)) return "N/A";
    return Number(num).toLocaleString("en-IN");
  }

  function fmtDelta(delta) {
    if (delta === null || delta === undefined) return { text: "N/A", cls: "neutral" };
    const prefix = delta > 0 ? "+" : "";
    const cls = delta > 0 ? "pos" : delta < 0 ? "neg" : "neutral";
    return { text: `${prefix}${fmtCurrency(delta)}`, cls };
  }

  function currentYearMonth() {
    const now = new Date();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    return `${now.getFullYear()}-${m}`;
  }

  function setBanner(el, type, message) {
    if (!message) {
      el.className = "banner hidden";
      el.textContent = "";
      return;
    }
    el.className = `banner ${type}`;
    el.textContent = message;
  }

  function switchTab(targetTab) {
    tabButtons.forEach((btn) => {
      const active = btn.dataset.tab === targetTab;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
    });
    tabPanels.forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${targetTab}`);
    });
    if (targetTab === "add") {
      if (!state.lookupsLoaded) {
        loadLookups();
      }
      if (!state.mappingsLoaded) {
        loadMappings();
      } else {
        renderAllowedMappingsSection();
        syncUpdaterAddDropdowns();
      }
      populateUpdaterPeriods();
      loadUpdaterRecords();
    } else if (targetTab === "config") {
      if (!state.lookupsLoaded) {
        loadLookups();
      } else {
        renderConfigFundCheckboxes();
      }
      loadConfigMappings();
    } else if (targetTab === "prompts") {
      loadPrompts();
    }
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  async function loadSummary() {
    setBanner(summaryBanner, "info", "Loading financial summary...");
    try {
      const res = await financeFetch("/api/v1/financial-status");
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.items = Array.isArray(data.items) ? data.items : [];
      state.months = [...new Set(state.items.map((i) => i.yearMonth))].sort().reverse();
      populateUpdaterPeriods();

      if (state.months.length === 0) {
        state.selectedMonth = null;
        monthSelect.innerHTML = "";
        setBanner(
          summaryBanner,
          "info",
          "No financial snapshots recorded yet. Switch to 'Add Finance Summary' to add your first entry."
        );
        renderSummary();
        return;
      }

      if (!state.selectedMonth || !state.months.includes(state.selectedMonth)) {
        state.selectedMonth = state.months[0];
      }
      monthSelect.innerHTML = state.months
        .map((m) => `<option value="${m}" ${m === state.selectedMonth ? "selected" : ""}>${m}</option>`)
        .join("");

      setBanner(summaryBanner, "", "");
      renderSummary();
    } catch (err) {
      setBanner(summaryBanner, "error", `Unable to load financial summary: ${err.message}`);
    }
  }

  const ASSET_PALETTE = [
    "#3b82f6",
    "#10b981",
    "#8b5cf6",
    "#f59e0b",
    "#06b6d4",
    "#ec4899",
    "#84cc16",
    "#f97316",
    "#14b8a6",
    "#6366f1",
    "#a855f7",
    "#ef4444",
  ];

  function renderDonutChart({
    container,
    readoutEl,
    noteEl,
    totals,
    getColor,
    noPositiveMessage,
  }) {
    noteEl.className = "chart-note hidden";
    noteEl.textContent = "";

    if (!totals || totals.size === 0) {
      container.innerHTML = `<div class="chart-empty">No data available for allocation chart.</div>`;
      readoutEl.textContent = "No allocation data";
      return;
    }

    const positive = [];
    const omitted = [];
    let idx = 0;
    totals.forEach((val, label) => {
      if (val > 0) {
        positive.push({ label, value: val, color: getColor(label, idx++) });
      } else {
        omitted.push(label);
      }
    });

    if (omitted.length > 0) {
      noteEl.className = "chart-note";
      noteEl.textContent = `Excluded non-positive categories: ${omitted.join(", ")}`;
    }

    if (positive.length === 0) {
      container.innerHTML = `<div class="chart-empty">${noPositiveMessage}</div>`;
      readoutEl.textContent = "No positive allocation for selected month";
      return;
    }

    const totalPos = positive.reduce((s, x) => s + x.value, 0);
    const cx = 100;
    const cy = 100;
    const rOuter = 82;
    const rInner = 48;

    let svgShapes = "";
    if (positive.length === 1) {
      const s = positive[0];
      const rMid = (rOuter + rInner) / 2;
      svgShapes = `<circle class="alloc-slice" data-idx="0" cx="${cx}" cy="${cy}" r="${rMid}" fill="none" stroke="${s.color}" stroke-width="${rOuter - rInner}" />`;
    } else {
      let angle = -Math.PI / 2;
      svgShapes = positive
        .map((s, i) => {
          const frac = s.value / totalPos;
          const endAngle = angle + frac * Math.PI * 2;
          const largeArc = frac > 0.5 ? 1 : 0;
          const x1o = cx + rOuter * Math.cos(angle);
          const y1o = cy + rOuter * Math.sin(angle);
          const x2o = cx + rOuter * Math.cos(endAngle);
          const y2o = cy + rOuter * Math.sin(endAngle);
          const x1i = cx + rInner * Math.cos(endAngle);
          const y1i = cy + rInner * Math.sin(endAngle);
          const x2i = cx + rInner * Math.cos(angle);
          const y2i = cy + rInner * Math.sin(angle);
          const d = [
            `M ${x1o.toFixed(2)} ${y1o.toFixed(2)}`,
            `A ${rOuter} ${rOuter} 0 ${largeArc} 1 ${x2o.toFixed(2)} ${y2o.toFixed(2)}`,
            `L ${x1i.toFixed(2)} ${y1i.toFixed(2)}`,
            `A ${rInner} ${rInner} 0 ${largeArc} 0 ${x2i.toFixed(2)} ${y2i.toFixed(2)}`,
            "Z",
          ].join(" ");
          angle = endAngle;
          return `<path class="alloc-slice" data-idx="${i}" d="${d}" fill="${s.color}" style="cursor:pointer;transition:opacity .15s" />`;
        })
        .join("");
    }

    const legendHtml = positive
      .map((s, i) => {
        const pct = ((s.value / totalPos) * 100).toFixed(1);
        return `<span class="legend-item alloc-legend" data-idx="${i}"><span class="legend-swatch" style="background:${s.color}"></span>${s.label} (${pct}%)</span>`;
      })
      .join("");

    container.innerHTML = `
      <svg viewBox="0 0 200 200" style="max-width:220px;margin:0 auto">
        ${svgShapes}
        <text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="var(--chart-axis)" font-size="10">Allocated</text>
        <text x="${cx}" y="${cy + 12}" text-anchor="middle" fill="var(--chart-label)" font-size="12" font-weight="600">${fmtCurrency(totalPos)}</text>
      </svg>
      <div class="chart-legend">${legendHtml}</div>
    `;

    readoutEl.textContent = "Hover or click a slice to inspect allocation";

    const selectSlice = (sliceIdx) => {
      const s = positive[sliceIdx];
      if (!s) return;
      const pct = ((s.value / totalPos) * 100).toFixed(1);
      readoutEl.textContent = `${s.label}: ${fmtCurrency(s.value)} (${pct}%)`;
      container.querySelectorAll(".alloc-slice").forEach((el) => {
        el.style.opacity = Number(el.dataset.idx) === sliceIdx ? "1" : "0.45";
      });
    };

    container.querySelectorAll(".alloc-slice, .alloc-legend").forEach((el) => {
      const i = Number(el.dataset.idx);
      el.addEventListener("mouseenter", () => selectSlice(i));
      el.addEventListener("click", () => selectSlice(i));
    });
  }

  function renderAllocationChart(currentItems) {
    const totals = new Map();
    (currentItems || []).forEach((item) => {
      totals.set(item.typeOfFund, (totals.get(item.typeOfFund) || 0) + Number(item.financialStatus || 0));
    });
    renderDonutChart({
      container: chartAllocationEl,
      readoutEl: chartAllocationReadout,
      noteEl: chartAllocationNote,
      totals,
      getColor: getFundColor,
      noPositiveMessage: `No positive fund-type balances to allocate for ${state.selectedMonth}.`,
    });
  }

  function renderAssetAllocationChart(currentItems) {
    const rawTotals = new Map();
    (currentItems || []).forEach((item) => {
      rawTotals.set(
        item.assetClassType,
        (rawTotals.get(item.assetClassType) || 0) + Number(item.financialStatus || 0)
      );
    });
    const sortedEntries = [...rawTotals.entries()].sort((a, b) => b[1] - a[1]);
    renderDonutChart({
      container: chartAssetAllocationEl,
      readoutEl: chartAssetAllocationReadout,
      noteEl: chartAssetAllocationNote,
      totals: new Map(sortedEntries),
      getColor: (_, idx) => ASSET_PALETTE[idx % ASSET_PALETTE.length],
      noPositiveMessage: `No positive asset-class balances to allocate for ${state.selectedMonth}.`,
    });
  }

  function addMonths(ym, delta) {
    const [y, m] = ym.split("-").map(Number);
    const total = y * 12 + (m - 1) + delta;
    const ny = Math.floor(total / 12);
    const nm = (total % 12) + 1;
    return `${ny}-${String(nm).padStart(2, "0")}`;
  }

  function buildMonthAxis(rangeKey, items, endMonth) {
    const recorded = [...new Set(items.map((i) => i.yearMonth))].sort();
    if (recorded.length === 0) return [];
    const earliest = recorded[0];
    const latest = endMonth || recorded[recorded.length - 1];

    const yearsMap = { "1y": 1, "2y": 2, "3y": 3, "5y": 5, "10y": 10 };
    const start =
      rangeKey === "all" || !yearsMap[rangeKey]
        ? earliest
        : addMonths(latest, -(yearsMap[rangeKey] * 12 - 1));

    const axis = [];
    let cur = start;
    while (cur <= latest) {
      axis.push(cur);
      cur = addMonths(cur, 1);
    }
    return axis;
  }

  function renderTrendChart() {
    const endMonth = state.selectedMonth;
    const scopedItems = endMonth
      ? state.items.filter((i) => i.yearMonth <= endMonth)
      : state.items;
    const axis = buildMonthAxis(state.chartRange, scopedItems, endMonth);
    if (axis.length === 0) {
      chartTrendEl.innerHTML = `<div class="chart-empty">No historical data available.</div>`;
      chartTrendReadout.textContent = "No trend data";
      return;
    }

    const fundNames = [...new Set(scopedItems.map((i) => i.typeOfFund))];
    const byMonthFund = new Map();
    scopedItems.forEach((i) => {
      const k = `${i.yearMonth}||${i.typeOfFund}`;
      byMonthFund.set(k, (byMonthFund.get(k) || 0) + Number(i.financialStatus || 0));
    });

    const series = fundNames.map((name, idx) => ({
      label: name,
      color: getFundColor(name, idx),
      values: axis.map((m) => {
        const k = `${m}||${name}`;
        return byMonthFund.has(k) ? byMonthFund.get(k) : null;
      }),
    }));

    const numericVals = series.flatMap((s) => s.values.filter((v) => v !== null));
    let minVal = numericVals.length ? Math.min(0, ...numericVals) : 0;
    let maxVal = numericVals.length ? Math.max(0, ...numericVals) : 100;
    if (minVal === maxVal) {
      minVal -= 100;
      maxVal += 100;
    }

    const W = 540;
    const H = 220;
    const padL = 56;
    const padR = 16;
    const padT = 16;
    const padB = 34;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const xAt = (i) => (axis.length === 1 ? padL + plotW / 2 : padL + (i / (axis.length - 1)) * plotW);
    const yAt = (v) => padT + ((maxVal - v) / (maxVal - minVal)) * plotH;

    let gridSvg = "";
    for (let t = 0; t <= 4; t++) {
      const val = minVal + ((maxVal - minVal) * t) / 4;
      const y = yAt(val);
      gridSvg += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="var(--chart-grid)" stroke-width="1" />`;
      gridSvg += `<text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="var(--chart-axis)" font-size="9">${fmtCurrency(Math.round(val))}</text>`;
    }

    if (minVal < 0 && maxVal > 0) {
      const y0 = yAt(0);
      gridSvg += `<line x1="${padL}" y1="${y0.toFixed(1)}" x2="${W - padR}" y2="${y0.toFixed(1)}" stroke="#4b5563" stroke-dasharray="4 3" stroke-width="1" />`;
    }

    const step = Math.max(1, Math.ceil(axis.length / 6));
    let xLabels = "";
    axis.forEach((m, i) => {
      if (i % step === 0 || i === axis.length - 1) {
        xLabels += `<text x="${xAt(i).toFixed(1)}" y="${H - 10}" text-anchor="middle" fill="var(--chart-axis)" font-size="9">${m}</text>`;
      }
    });

    const seriesSvg = series
      .map((s) => {
        let out = "";
        let seg = [];
        const flushSeg = () => {
          if (seg.length >= 2) {
            const pts = seg.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
            out += `<polyline fill="none" stroke="${s.color}" stroke-width="2" points="${pts}" />`;
          }
          seg = [];
        };

        s.values.forEach((v, i) => {
          if (v === null) {
            flushSeg();
          } else {
            const pt = { x: xAt(i), y: yAt(v) };
            seg.push(pt);
            out += `<circle cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="3" fill="${s.color}" />`;
          }
        });
        flushSeg();
        return out;
      })
      .join("");

    const colW = axis.length === 1 ? plotW : plotW / (axis.length - 1);
    const hoverCols = axis
      .map((m, i) => {
        const x = Math.max(padL, xAt(i) - colW / 2);
        return `<rect class="trend-col" data-idx="${i}" x="${x.toFixed(1)}" y="${padT}" width="${colW.toFixed(1)}" height="${plotH}" fill="transparent" style="cursor:crosshair" />`;
      })
      .join("");

    const legendHtml = series
      .map(
        (s) =>
          `<span class="legend-item"><span class="legend-swatch" style="background:${s.color}"></span>${s.label}</span>`
      )
      .join("");

    chartTrendEl.innerHTML = `
      <svg viewBox="0 0 ${W} ${H}">
        ${gridSvg}
        ${xLabels}
        <line id="trend-guide" x1="0" y1="${padT}" x2="0" y2="${H - padB}" stroke="#93c5fd" stroke-width="1" stroke-dasharray="3 3" visibility="hidden" />
        ${seriesSvg}
        ${hoverCols}
      </svg>
      <div class="chart-legend">${legendHtml}</div>
    `;

    chartTrendReadout.textContent = "Hover or click a month to inspect values";

    const guide = chartTrendEl.querySelector("#trend-guide");
    const selectMonthPoint = (i) => {
      const m = axis[i];
      if (!m) return;
      const gx = xAt(i).toFixed(1);
      guide.setAttribute("x1", gx);
      guide.setAttribute("x2", gx);
      guide.setAttribute("visibility", "visible");

      const parts = series.map((s) => {
        const v = s.values[i];
        return `${s.label}: ${v === null ? "Missing" : fmtCurrency(v)}`;
      });
      chartTrendReadout.textContent = `${m} → ${parts.join(" | ")}`;
    };

    chartTrendEl.querySelectorAll(".trend-col").forEach((el) => {
      const i = Number(el.dataset.idx);
      el.addEventListener("mouseenter", () => selectMonthPoint(i));
      el.addEventListener("click", () => selectMonthPoint(i));
    });
  }

  function sortRows(rows, sortCfg) {
    if (!sortCfg || !sortCfg.col) return rows;
    const { col, dir } = sortCfg;
    return [...rows].sort((a, b) => {
      const av = a[col];
      const bv = b[col];
      if (av === null && bv === null) return 0;
      if (av === null) return 1;
      if (bv === null) return -1;
      if (typeof av === "string" || typeof bv === "string") {
        const cmp = String(av).localeCompare(String(bv), undefined, { sensitivity: "base" });
        return dir === "asc" ? cmp : -cmp;
      }
      return dir === "asc" ? av - bv : bv - av;
    });
  }

  function updateSortIndicators() {
    document.querySelectorAll("th.sortable").forEach((th) => {
      const tbl = th.dataset.table;
      const col = th.dataset.sort;
      const cfg = state.sort[tbl];
      const ind = th.querySelector(".sort-ind");
      if (!ind) return;
      if (cfg && cfg.col === col) {
        ind.textContent = cfg.dir === "asc" ? "▲" : "▼";
      } else {
        ind.textContent = "";
      }
    });
  }

  function renderSummary() {
    if (!state.selectedMonth) {
      summaryCards.innerHTML = "";
      fundSummaryBody.innerHTML = "";
      fundSummaryFoot.innerHTML = "";
      lineItemsBody.innerHTML = "";
      lineItemsFoot.innerHTML = "";
      renderAllocationChart([]);
      renderTrendChart();
      return;
    }

    const idx = state.months.indexOf(state.selectedMonth);
    const prevMonth = idx >= 0 && idx + 1 < state.months.length ? state.months[idx + 1] : null;

    const currentItems = state.items.filter((i) => i.yearMonth === state.selectedMonth);
    const prevItems = prevMonth ? state.items.filter((i) => i.yearMonth === prevMonth) : [];

    const netTotal = currentItems.reduce((sum, i) => sum + Number(i.financialStatus || 0), 0);
    const prevNetTotal = prevMonth
      ? prevItems.reduce((sum, i) => sum + Number(i.financialStatus || 0), 0)
      : null;
    const netDelta = prevNetTotal !== null ? netTotal - prevNetTotal : null;
    const netDeltaInfo = fmtDelta(netDelta);
    const pctText =
      prevNetTotal && netDelta !== null
        ? ` (${((netDelta / Math.abs(prevNetTotal)) * 100).toFixed(1)}%)`
        : "";

    const totalAssets = currentItems
      .filter((i) => i.financialStatus > 0)
      .reduce((s, i) => s + i.financialStatus, 0);
    const totalDebt = currentItems
      .filter((i) => i.financialStatus < 0)
      .reduce((s, i) => s + i.financialStatus, 0);

    summaryCards.innerHTML = `
      <div class="card">
        <div class="card-label">Net Worth (${state.selectedMonth})</div>
        <div class="card-value ${netTotal < 0 ? "neg" : ""}">${fmtCurrency(netTotal)}</div>
        <div class="card-sub">vs ${prevMonth || "no prior month"}</div>
      </div>
      <div class="card">
        <div class="card-label">Monthly Progress (Δ)</div>
        <div class="card-value ${netDeltaInfo.cls}">${netDeltaInfo.text}${pctText}</div>
        <div class="card-sub">Previous: ${fmtCurrency(prevNetTotal)}</div>
      </div>
      <div class="card">
        <div class="card-label">Gross Assets</div>
        <div class="card-value pos">${fmtCurrency(totalAssets)}</div>
        <div class="card-sub">${currentItems.length} snapshot entries</div>
      </div>
      <div class="card">
        <div class="card-label">Total Liabilities</div>
        <div class="card-value ${totalDebt < 0 ? "neg" : "neutral"}">${fmtCurrency(totalDebt)}</div>
        <div class="card-sub">Negative balances netted</div>
      </div>
    `;

    // Fund-type subtotals + Total row
    const fundNames = [...new Set([...currentItems, ...prevItems].map((i) => i.typeOfFund))];
    const fundRows = fundNames.map((fund) => {
      const current = currentItems
        .filter((i) => i.typeOfFund === fund)
        .reduce((s, i) => s + i.financialStatus, 0);
      const previous = prevMonth
        ? prevItems.filter((i) => i.typeOfFund === fund).reduce((s, i) => s + i.financialStatus, 0)
        : null;
      const delta = previous !== null ? current - previous : null;
      return { fund, current, previous, delta };
    });

    const totalCurrent = fundRows.reduce((s, r) => s + r.current, 0);
    const totalPrevious = prevMonth ? fundRows.reduce((s, r) => s + (r.previous || 0), 0) : null;
    const totalDelta = totalPrevious !== null ? totalCurrent - totalPrevious : null;
    const totalDeltaInfo = fmtDelta(totalDelta);

    fundSummaryBody.innerHTML = sortRows(fundRows, state.sort.fund)
      .map((r) => {
        const d = fmtDelta(r.delta);
        return `
          <tr>
            <td>${r.fund}</td>
            <td class="num ${r.current < 0 ? "neg" : ""}">${fmtCurrency(r.current)}</td>
            <td class="num">${fmtCurrency(r.previous)}</td>
            <td class="num ${d.cls}">${d.text}</td>
          </tr>
        `;
      })
      .join("");

    fundSummaryFoot.innerHTML = `
      <tr>
        <td>Total</td>
        <td class="num ${totalCurrent < 0 ? "neg" : ""}">${fmtCurrency(totalCurrent)}</td>
        <td class="num">${fmtCurrency(totalPrevious)}</td>
        <td class="num ${totalDeltaInfo.cls}">${totalDeltaInfo.text}</td>
      </tr>
    `;

    // Line-item breakdown
    const prevLookup = new Map(
      prevItems.map((i) => [`${i.typeOfFund}||${i.assetClassType}`, i.financialStatus])
    );
    const assetRows = currentItems.map((item) => {
      const key = `${item.typeOfFund}||${item.assetClassType}`;
      const previous = prevMonth ? (prevLookup.has(key) ? prevLookup.get(key) : 0) : null;
      const delta = previous !== null ? item.financialStatus - previous : null;
      return {
        typeOfFund: item.typeOfFund,
        assetClassType: item.assetClassType,
        current: item.financialStatus,
        previous,
        delta,
      };
    });

    lineItemsBody.innerHTML = sortRows(assetRows, state.sort.asset)
      .map((r) => {
        const d = fmtDelta(r.delta);
        return `
          <tr>
            <td>${r.typeOfFund}</td>
            <td>${r.assetClassType}</td>
            <td class="num ${r.current < 0 ? "neg" : ""}">${fmtCurrency(r.current)}</td>
            <td class="num">${fmtCurrency(r.previous)}</td>
            <td class="num ${d.cls}">${d.text}</td>
          </tr>
        `;
      })
      .join("");

    const assetTotalCurrent = assetRows.reduce((s, r) => s + r.current, 0);
    const assetTotalPrevious = prevMonth ? assetRows.reduce((s, r) => s + (r.previous || 0), 0) : null;
    const assetTotalDelta = assetTotalPrevious !== null ? assetTotalCurrent - assetTotalPrevious : null;
    const assetTotalDeltaInfo = fmtDelta(assetTotalDelta);

    lineItemsFoot.innerHTML = `
      <tr>
        <td>Total</td>
        <td></td>
        <td class="num ${assetTotalCurrent < 0 ? "neg" : ""}">${fmtCurrency(assetTotalCurrent)}</td>
        <td class="num">${fmtCurrency(assetTotalPrevious)}</td>
        <td class="num ${assetTotalDeltaInfo.cls}">${assetTotalDeltaInfo.text}</td>
      </tr>
    `;

    updateSortIndicators();
    renderAllocationChart(currentItems);
    renderAssetAllocationChart(currentItems);
    renderTrendChart();
  }

  document.querySelectorAll("th.sortable").forEach((th) => {
    th.addEventListener("click", () => {
      const tbl = th.dataset.table;
      const col = th.dataset.sort;
      const cfg = state.sort[tbl];
      if (!cfg) return;
      const isTextCol = col === "fund" || col === "typeOfFund" || col === "assetClassType";
      if (cfg.col === col) {
        cfg.dir = cfg.dir === "desc" ? "asc" : "desc";
      } else {
        cfg.col = col;
        cfg.dir = isTextCol ? "asc" : "desc";
      }
      renderSummary();
    });
  });

  monthSelect.addEventListener("change", () => {
    state.selectedMonth = monthSelect.value;
    renderSummary();
  });

  chartRangeSelect.addEventListener("change", () => {
    state.chartRange = chartRangeSelect.value;
    renderTrendChart();
  });

  refreshBtn.addEventListener("click", loadSummary);

  async function loadLookups() {
    setBanner(addStatusBanner, "info", "Loading fund types and asset classes...");
    try {
      const res = await financeFetch("/api/v1/financial-status/lookups");
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.lookups = {
        typeOfFund: Array.isArray(data.typeOfFund) ? data.typeOfFund : [],
        assetClassType: Array.isArray(data.assetClassType) ? data.assetClassType : [],
      };
      state.lookupsLoaded = true;
      setBanner(addStatusBanner, "", "");
      renderConfigFundCheckboxes();
      syncUpdaterAddDropdowns();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Unable to load lookup dropdowns: ${err.message}`);
    }
  }

  async function loadMappings() {
    try {
      const res = await financeFetch("/api/v1/financial-status/mappings");
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.activeMappings = Array.isArray(data.mappings) ? data.mappings : [];
      state.mappingsLoaded = true;
      renderAllowedMappingsSection();
      syncUpdaterAddDropdowns();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Unable to load allowed mappings: ${err.message}`);
    }
  }

  function renderAllowedMappingsSection() {
    updaterAllowedMappings.innerHTML = "";
    if (!state.activeMappings || state.activeMappings.length === 0) {
      updaterAllowedMappings.innerHTML = `<tr><td colspan="2" class="empty-row">No active Type of Fund to Asset Class / Type mappings configured.</td></tr>`;
      return;
    }

    const grouped = new Map();
    state.activeMappings.forEach((m) => {
      if (!grouped.has(m.typeOfFund)) grouped.set(m.typeOfFund, []);
      grouped.get(m.typeOfFund).push(m.assetClassType);
    });

    grouped.forEach((assets, fund) => {
      const tr = document.createElement("tr");

      const tdFund = document.createElement("td");
      tdFund.textContent = fund;

      const tdAssets = document.createElement("td");
      const chips = document.createElement("div");
      chips.className = "mapping-chips";
      assets.forEach((asset) => {
        const chip = document.createElement("span");
        chip.className = "mapping-chip";
        chip.textContent = asset;
        chips.appendChild(chip);
      });
      tdAssets.appendChild(chips);

      tr.append(tdFund, tdAssets);
      updaterAllowedMappings.appendChild(tr);
    });
  }

  function syncUpdaterAddDropdowns() {
    const existingKeys = new Set(
      state.updaterRecords.map((r) => `${r.typeOfFund}|${r.assetClassType}`)
    );
    const available = state.activeMappings.filter(
      (m) => !existingKeys.has(`${m.typeOfFund}|${m.assetClassType}`)
    );

    if (available.length === 0) {
      updaterAddFund.innerHTML = `<option value="">None available</option>`;
      updaterAddAsset.innerHTML = `<option value="">None available</option>`;
      updaterAddFund.disabled = true;
      updaterAddAsset.disabled = true;
      updaterAddStatus.disabled = true;
      updaterAddSubmit.disabled = true;
      updaterAddForm.classList.add("disabled");
      if (state.mappingsLoaded) {
        const msg =
          state.activeMappings.length === 0
            ? "No active Type of Fund and Asset Class / Type mappings are configured. Use Config Mapping to add or activate one."
            : `All allowed Type of Fund and Asset Class / Type combinations are already recorded for ${state.updaterPeriod || currentYearMonth()}.`;
        setBanner(updaterAddEmptyMsg, "info", msg);
      }
      return;
    }

    updaterAddFund.disabled = false;
    updaterAddAsset.disabled = false;
    updaterAddStatus.disabled = false;
    updaterAddSubmit.disabled = false;
    updaterAddForm.classList.remove("disabled");
    setBanner(updaterAddEmptyMsg, "", "");

    const availableFunds = [...new Set(available.map((m) => m.typeOfFund))];
    const selectedFund = availableFunds.includes(updaterAddFund.value)
      ? updaterAddFund.value
      : availableFunds[0];
    updaterAddFund.innerHTML = buildOptions(availableFunds, selectedFund);

    const availableAssets = available
      .filter((m) => m.typeOfFund === selectedFund)
      .map((m) => m.assetClassType);
    const selectedAsset = availableAssets.includes(updaterAddAsset.value)
      ? updaterAddAsset.value
      : availableAssets[0];
    updaterAddAsset.innerHTML = buildOptions(availableAssets, selectedAsset);
  }

  updaterAddFund.addEventListener("change", () => {
    syncUpdaterAddDropdowns();
  });

  function buildOptions(list, selectedValue) {
    return list
      .map(
        (val) =>
          `<option value="${val}" ${val === selectedValue ? "selected" : ""}>${val}</option>`
      )
      .join("");
  }

  function populateUpdaterPeriods() {
    const cur = currentYearMonth();
    const periods = [...new Set([cur, ...state.months])].sort().reverse();
    if (!state.updaterPeriod || !periods.includes(state.updaterPeriod)) {
      state.updaterPeriod = cur;
    }
    updaterPeriodSelect.innerHTML = buildOptions(periods, state.updaterPeriod);
  }

  async function loadUpdaterRecords() {
    const period = state.updaterPeriod || currentYearMonth();
    state.updaterPeriod = period;
    try {
      const res = await financeFetch(`/api/v1/financial-status?yearMonth=${encodeURIComponent(period)}`);
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.updaterRecords = Array.isArray(data.items) ? data.items : [];
      state.editingRecordId = null;
      renderUpdaterRecords();
      syncUpdaterAddDropdowns();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Unable to load records for ${period}: ${err.message}`);
    }
  }

  function renderUpdaterRecords() {
    updaterRecordsBody.innerHTML = "";
    if (state.updaterRecords.length === 0) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td colspan="4" class="empty-row">No financial status records found for ${state.updaterPeriod}. Use the form above to add one.</td>`;
      updaterRecordsBody.appendChild(tr);
      return;
    }

    state.updaterRecords.forEach((rec) => {
      const tr = document.createElement("tr");
      const isEditing = state.editingRecordId === rec.id;

      const tdFund = document.createElement("td");
      tdFund.textContent = rec.typeOfFund;

      const tdAsset = document.createElement("td");
      tdAsset.textContent = rec.assetClassType;

      const tdStatus = document.createElement("td");
      tdStatus.className = "num";

      const tdActions = document.createElement("td");
      const actionGroup = document.createElement("div");
      actionGroup.className = "action-group";

      if (isEditing) {
        const input = document.createElement("input");
        input.type = "number";
        input.step = "1";
        input.className = "row-input inline-edit-input";
        input.value = String(rec.financialStatus);
        tdStatus.appendChild(input);

        const saveBtn = document.createElement("button");
        saveBtn.type = "button";
        saveBtn.className = "btn btn-primary";
        saveBtn.textContent = "Save";
        saveBtn.addEventListener("click", () => handleUpdateRecord(rec, input.value));

        const cancelBtn = document.createElement("button");
        cancelBtn.type = "button";
        cancelBtn.className = "btn btn-secondary";
        cancelBtn.textContent = "Cancel";
        cancelBtn.addEventListener("click", () => {
          state.editingRecordId = null;
          renderUpdaterRecords();
        });

        actionGroup.append(saveBtn, cancelBtn);
      } else {
        tdStatus.textContent = fmtCurrency(rec.financialStatus);

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-secondary";
        editBtn.textContent = "Edit";
        editBtn.addEventListener("click", () => {
          state.editingRecordId = rec.id;
          renderUpdaterRecords();
        });

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn btn-danger";
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => handleDeleteRecord(rec));

        actionGroup.append(editBtn, deleteBtn);
      }

      tdActions.appendChild(actionGroup);
      tr.append(tdFund, tdAsset, tdStatus, tdActions);
      updaterRecordsBody.appendChild(tr);
    });
  }

  async function handleUpdateRecord(rec, rawValue) {
    if (rawValue === "" || Number.isNaN(Number(rawValue)) || !Number.isInteger(Number(rawValue))) {
      setBanner(addStatusBanner, "error", "Current Status must be a valid integer.");
      return;
    }
    const confirmed = await requestConfirmation({
      title: "Confirm Update",
      message: `Update ${rec.typeOfFund} / ${rec.assetClassType} for ${rec.yearMonth} to ${fmtCurrency(Number(rawValue))}?`,
      confirmText: "Confirm",
      confirmClass: "btn btn-primary",
    });
    if (!confirmed) return;
    setBanner(addStatusBanner, "info", "Updating record...");
    try {
      const res = await financeFetch(`/api/v1/financial-status/${rec.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          yearMonth: rec.yearMonth,
          typeOfFund: rec.typeOfFund,
          assetClassType: rec.assetClassType,
          financialStatus: Number(rawValue),
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          addStatusBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Update failed"}`
        );
        return;
      }
      state.editingRecordId = null;
      setBanner(
        addStatusBanner,
        "success",
        `Updated ${rec.typeOfFund} / ${rec.assetClassType} for ${rec.yearMonth}.`
      );
      await loadUpdaterRecords();
      await loadSummary();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  async function handleDeleteRecord(rec) {
    const confirmed = await requestConfirmation({
      title: "Confirm Delete",
      message: `Delete ${rec.typeOfFund} / ${rec.assetClassType} (${fmtCurrency(rec.financialStatus)}) for ${rec.yearMonth}?`,
      confirmText: "Confirm",
      confirmClass: "btn btn-danger",
    });
    if (!confirmed) return;
    setBanner(addStatusBanner, "info", "Deleting record...");
    try {
      const res = await financeFetch(`/api/v1/financial-status/${rec.id}`, {
        method: "DELETE",
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          addStatusBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Delete failed"}`
        );
        return;
      }
      setBanner(
        addStatusBanner,
        "success",
        `Deleted ${rec.typeOfFund} / ${rec.assetClassType} for ${rec.yearMonth}.`
      );
      await loadUpdaterRecords();
      await loadSummary();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  updaterPeriodSelect.addEventListener("change", () => {
    state.updaterPeriod = updaterPeriodSelect.value;
    setBanner(addStatusBanner, "", "");
    loadUpdaterRecords();
  });

  updaterRefreshBtn.addEventListener("click", loadUpdaterRecords);

  updaterAddForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const yearMonth = state.updaterPeriod || updaterPeriodSelect.value || currentYearMonth();
    const typeOfFund = updaterAddFund.value;
    const assetClassType = updaterAddAsset.value;
    const rawStatus = updaterAddStatus.value;

    if (!typeOfFund || !assetClassType) {
      setBanner(addStatusBanner, "error", "Please select both Type of Fund and Asset Class / Type.");
      return;
    }
    if (rawStatus === "" || Number.isNaN(Number(rawStatus)) || !Number.isInteger(Number(rawStatus))) {
      setBanner(addStatusBanner, "error", "Current Status must be a valid integer.");
      return;
    }

    const confirmed = await requestConfirmation({
      title: "Confirm Add Record",
      message: `Add ${typeOfFund} / ${assetClassType} (${fmtCurrency(Number(rawStatus))}) for ${yearMonth}?`,
      confirmText: "Confirm",
      confirmClass: "btn btn-primary",
    });
    if (!confirmed) return;

    const payload = [
      {
        yearMonth,
        typeOfFund,
        assetClassType,
        financialStatus: Number(rawStatus),
      },
    ];

    setBanner(addStatusBanner, "info", "Adding financial status record...");
    try {
      const res = await financeFetch("/api/v1/financial-status", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          addStatusBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Submission failed"}`
        );
        return;
      }
      setBanner(
        addStatusBanner,
        "success",
        `Success (HTTP ${res.status}): Added ${typeOfFund} / ${assetClassType} for ${yearMonth}.`
      );
      updaterAddStatus.value = "";
      await loadUpdaterRecords();
      await loadSummary();
    } catch (err) {
      setBanner(addStatusBanner, "error", `Network error: ${err.message}`);
    }
  });

  function renderConfigFundCheckboxes() {
    if (!configFundCheckboxes) return;
    configFundCheckboxes.innerHTML = "";
    state.lookups.typeOfFund.forEach((fund) => {
      const label = document.createElement("label");
      label.className = "checkbox-item";

      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.value = fund;

      const span = document.createElement("span");
      span.textContent = fund;

      label.append(cb, span);
      configFundCheckboxes.appendChild(label);
    });
  }

  async function loadConfigMappings() {
    try {
      const res = await financeFetch("/api/v1/financial-status/mappings?includeInactive=true");
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.allMappings = Array.isArray(data.mappings) ? data.mappings : [];
      renderConfigMappingsTable();
    } catch (err) {
      setBanner(configStatusBanner, "error", `Unable to load mappings: ${err.message}`);
    }
  }

  function renderConfigMappingsTable() {
    configMappingsBody.innerHTML = "";
    if (state.allMappings.length === 0) {
      configMappingsBody.innerHTML = `<tr><td colspan="4" class="empty-row">No mappings configured.</td></tr>`;
      return;
    }

    const grouped = new Map();
    state.allMappings.forEach((m) => {
      if (!grouped.has(m.assetClassId)) {
        grouped.set(m.assetClassId, {
          assetClassId: m.assetClassId,
          assetClassType: m.assetClassType,
          isActive: m.isActive,
          funds: [],
        });
      }
      grouped.get(m.assetClassId).funds.push(m.typeOfFund);
    });

    grouped.forEach((asset) => {
      const tr = document.createElement("tr");

      const tdName = document.createElement("td");
      tdName.textContent = asset.assetClassType;

      const tdFunds = document.createElement("td");
      const chips = document.createElement("div");
      chips.className = "mapping-chips";
      asset.funds.forEach((fund) => {
        const chip = document.createElement("span");
        chip.className = "mapping-chip";
        chip.textContent = fund;
        chips.appendChild(chip);
      });
      tdFunds.appendChild(chips);

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = `status-badge ${asset.isActive ? "active" : "inactive"}`;
      badge.textContent = asset.isActive ? "Active" : "Inactive";
      tdStatus.appendChild(badge);

      const tdActions = document.createElement("td");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = asset.isActive ? "btn btn-danger" : "btn btn-primary";
      btn.textContent = asset.isActive ? "Soft Delete" : "Re-activate";
      btn.addEventListener("click", () => handleToggleAssetStatus(asset));
      tdActions.appendChild(btn);

      tr.append(tdName, tdFunds, tdStatus, tdActions);
      configMappingsBody.appendChild(tr);
    });
  }

  async function handleToggleAssetStatus(asset) {
    const nextActive = !asset.isActive;
    const actionLabel = nextActive ? "Re-activate" : "Soft Delete";
    setBanner(configStatusBanner, "info", `${actionLabel} in progress...`);
    try {
      const res = await financeFetch(`/api/v1/financial-status/asset-classes/${asset.assetClassId}/status`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ isActive: nextActive }),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          configStatusBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Update failed"}`
        );
        return;
      }
      setBanner(
        configStatusBanner,
        "success",
        `${asset.assetClassType} is now ${nextActive ? "Active" : "Inactive"}.`
      );
      await Promise.all([loadConfigMappings(), loadMappings(), loadLookups()]);
    } catch (err) {
      setBanner(configStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  configRefreshBtn.addEventListener("click", loadConfigMappings);

  configAddForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const assetClassType = configAssetName.value.trim();
    const typeOfFunds = [...configFundCheckboxes.querySelectorAll("input[type='checkbox']:checked")].map(
      (cb) => cb.value
    );

    if (!assetClassType) {
      setBanner(configStatusBanner, "error", "Please enter an Asset Class / Type name.");
      return;
    }
    if (typeOfFunds.length === 0) {
      setBanner(configStatusBanner, "error", "Please select at least one Type of Fund.");
      return;
    }

    setBanner(configStatusBanner, "info", "Adding Asset Class / Type mapping...");
    try {
      const res = await financeFetch("/api/v1/financial-status/mappings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ assetClassType, typeOfFunds }),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          configStatusBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Creation failed"}`
        );
        return;
      }
      setBanner(
        configStatusBanner,
        "success",
        `Added '${assetClassType}' mapped to ${typeOfFunds.join(", ")}.`
      );
      configAssetName.value = "";
      configFundCheckboxes.querySelectorAll("input[type='checkbox']").forEach((cb) => {
        cb.checked = false;
      });
      await Promise.all([loadConfigMappings(), loadMappings(), loadLookups()]);
    } catch (err) {
      setBanner(configStatusBanner, "error", `Network error: ${err.message}`);
    }
  });

  function applyTheme(theme) {
    const resolved = theme === "light" ? "light" : "dark";
    document.documentElement.dataset.theme = resolved;
    if (themeToggleBtn) {
      const isLight = resolved === "light";
      themeToggleBtn.textContent = isLight ? "☀️ Light" : "🌙 Dark";
      themeToggleBtn.setAttribute("aria-pressed", String(isLight));
    }
  }

  function initTheme() {
    let saved = "dark";
    try {
      saved = localStorage.getItem("motohub-theme") || localStorage.getItem("financeStatusTheme") || "dark";
    } catch (_) {
      saved = "dark";
    }
    applyTheme(saved);
  }

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
      applyTheme(next);
      try {
        localStorage.setItem("motohub-theme", next);
        localStorage.setItem("financeStatusTheme", next);
      } catch (_) {
        // Ignore storage restrictions
      }
    });
  }

  document.querySelectorAll(".btn-print").forEach((btn) => {
    btn.addEventListener("click", () => window.print());
  });

  async function loadPrompts() {
    try {
      const res = await financeFetch("/api/v1/prompts");
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      state.prompts = Array.isArray(data.items) ? data.items : [];
      state.editingPromptId = null;
      renderPrompts();
    } catch (err) {
      setBanner(promptsStatusBanner, "error", `Unable to load prompts: ${err.message}`);
    }
  }

  async function copyPromptText(prompt) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(prompt.promptText);
      } else {
        const ta = document.createElement("textarea");
        ta.value = prompt.promptText;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
      }
      setBanner(promptsStatusBanner, "success", `Copied '${prompt.title}' to clipboard.`);
    } catch (err) {
      setBanner(promptsStatusBanner, "error", `Unable to copy prompt: ${err.message}`);
    }
  }

  function renderPrompts() {
    if (!promptsListEl) return;
    promptsListEl.innerHTML = "";
    if (!state.prompts || state.prompts.length === 0) {
      promptsListEl.innerHTML = `<div class="card empty-row">No saved prompts yet. Use the form above to add one.</div>`;
      return;
    }

    state.prompts.forEach((p) => {
      const card = document.createElement("div");
      card.className = "card prompt-card";

      if (state.editingPromptId === p.id) {
        const titleGroup = document.createElement("div");
        titleGroup.className = "field-group";
        const titleLabel = document.createElement("label");
        titleLabel.textContent = "Prompt Title";
        const titleInput = document.createElement("input");
        titleInput.type = "text";
        titleInput.value = p.title;
        titleGroup.append(titleLabel, titleInput);

        const textGroup = document.createElement("div");
        textGroup.className = "field-group";
        const textLabel = document.createElement("label");
        textLabel.textContent = "Prompt Content";
        const textArea = document.createElement("textarea");
        textArea.className = "prompt-textarea";
        textArea.rows = 6;
        textArea.value = p.promptText;
        textGroup.append(textLabel, textArea);

        const actions = document.createElement("div");
        actions.className = "action-group prompt-actions";
        const saveBtn = document.createElement("button");
        saveBtn.type = "button";
        saveBtn.className = "btn btn-primary";
        saveBtn.textContent = "Save";
        saveBtn.addEventListener("click", () => handleUpdatePrompt(p, titleInput.value, textArea.value));

        const cancelBtn = document.createElement("button");
        cancelBtn.type = "button";
        cancelBtn.className = "btn btn-secondary";
        cancelBtn.textContent = "Cancel";
        cancelBtn.addEventListener("click", () => {
          state.editingPromptId = null;
          renderPrompts();
        });

        actions.append(saveBtn, cancelBtn);
        card.append(titleGroup, textGroup, actions);
      } else {
        const header = document.createElement("div");
        header.className = "prompt-header";

        const titleWrap = document.createElement("div");
        const titleEl = document.createElement("div");
        titleEl.className = "prompt-title";
        titleEl.textContent = p.title;
        const metaEl = document.createElement("div");
        metaEl.className = "prompt-meta";
        metaEl.textContent = `Updated: ${p.updatedAt}`;
        titleWrap.append(titleEl, metaEl);

        const actions = document.createElement("div");
        actions.className = "action-group prompt-actions";

        const copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "btn";
        copyBtn.textContent = "Copy";
        copyBtn.addEventListener("click", () => copyPromptText(p));

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-secondary";
        editBtn.textContent = "Edit";
        editBtn.addEventListener("click", () => {
          state.editingPromptId = p.id;
          renderPrompts();
        });

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn btn-danger";
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => handleDeletePrompt(p));

        actions.append(copyBtn, editBtn, deleteBtn);
        header.append(titleWrap, actions);

        const bodyEl = document.createElement("pre");
        bodyEl.className = "prompt-body";
        bodyEl.textContent = p.promptText;

        card.append(header, bodyEl);
      }

      promptsListEl.appendChild(card);
    });
  }

  async function handleUpdatePrompt(prompt, rawTitle, rawText) {
    const title = rawTitle.trim();
    if (!title || !rawText || !rawText.trim()) {
      setBanner(promptsStatusBanner, "error", "Both Prompt Title and Prompt Content are required.");
      return;
    }
    const confirmed = await requestConfirmation({
      title: "Confirm Update Prompt",
      message: `Update prompt '${title}'?`,
      confirmText: "Confirm",
      confirmClass: "btn btn-primary",
    });
    if (!confirmed) return;

    setBanner(promptsStatusBanner, "info", "Updating prompt...");
    try {
      const res = await financeFetch(`/api/v1/prompts/${prompt.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, promptText: rawText }),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(promptsStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Update failed"}`);
        return;
      }
      state.editingPromptId = null;
      setBanner(promptsStatusBanner, "success", `Updated prompt '${data.title}'.`);
      await loadPrompts();
    } catch (err) {
      setBanner(promptsStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  async function handleDeletePrompt(prompt) {
    const confirmed = await requestConfirmation({
      title: "Confirm Delete Prompt",
      message: `Delete prompt '${prompt.title}'?`,
      confirmText: "Confirm",
      confirmClass: "btn btn-danger",
    });
    if (!confirmed) return;

    setBanner(promptsStatusBanner, "info", "Deleting prompt...");
    try {
      const res = await financeFetch(`/api/v1/prompts/${prompt.id}`, { method: "DELETE" });
      const data = await res.json();
      if (!res.ok) {
        setBanner(promptsStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Delete failed"}`);
        return;
      }
      setBanner(promptsStatusBanner, "success", `Deleted prompt '${prompt.title}'.`);
      await loadPrompts();
    } catch (err) {
      setBanner(promptsStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  if (promptsRefreshBtn) {
    promptsRefreshBtn.addEventListener("click", loadPrompts);
  }

  if (promptsAddForm) {
    promptsAddForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const title = promptsAddTitle.value.trim();
      const promptText = promptsAddText.value;
      if (!title || !promptText || !promptText.trim()) {
        setBanner(promptsStatusBanner, "error", "Both Prompt Title and Prompt Content are required.");
        return;
      }

      const confirmed = await requestConfirmation({
        title: "Confirm Add Prompt",
        message: `Save new prompt '${title}'?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(promptsStatusBanner, "info", "Saving prompt...");
      try {
        const res = await financeFetch("/api/v1/prompts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ title, promptText }),
        });
        const data = await res.json();
        if (!res.ok) {
          setBanner(promptsStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        promptsAddTitle.value = "";
        promptsAddText.value = "";
        setBanner(promptsStatusBanner, "success", `Saved prompt '${data.title}'.`);
        await loadPrompts();
      } catch (err) {
        setBanner(promptsStatusBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  // Initial load
  initTheme();
  loadSummary();
})();
