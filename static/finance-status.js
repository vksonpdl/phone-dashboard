(() => {
  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") || "" : "";
  }

  async function financeFetch(url, options = {}) {
    const opts = { credentials: "same-origin", ...options };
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

  async function parseJsonResponse(res) {
    const text = await res.text();
    if (!text) return {};
    try {
      return JSON.parse(text);
    } catch (_) {
      return { error: `Unexpected non-JSON response (HTTP ${res.status})` };
    }
  }

  const state = {
    items: [],
    months: [],
    selectedMonth: null,
    chartRange: "1y",
    sort: {
      fund: { col: null, dir: "desc" },
      asset: { col: null, dir: "desc" },
      gold: { col: null, dir: "asc" },
      updater: { col: null, dir: "asc" },
      loanPayments: { col: "paymentDate", dir: "asc" },
      bpSummary: { col: "paymentType", dir: "asc" },
      bpDetail: { col: "category", dir: "asc" },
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
    gold: {
      scheme: null,
      entries: [],
      totals: { count: 0, totalAmount: 0, totalWeightGrams: 0 },
      editingEntryId: null,
    },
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
  const updaterOpenAddModalBtn = document.getElementById("updater-open-add-modal-btn");
  const updaterAddModal = document.getElementById("updater-add-modal");
  const updaterAddCloseBtn = document.getElementById("updater-add-close-btn");
  const updaterAddCancelBtn = document.getElementById("updater-add-cancel-btn");
  const updaterModalBanner = document.getElementById("updater-modal-banner");
  const configRefreshBtn = document.getElementById("config-refresh-btn");
  const configStatusBanner = document.getElementById("config-status-banner");
  const configOpenAddModalBtn = document.getElementById("config-open-add-modal-btn");
  const configAddModal = document.getElementById("config-add-modal");
  const configAddCloseBtn = document.getElementById("config-add-close-btn");
  const configAddCancelBtn = document.getElementById("config-add-cancel-btn");
  const configModalBanner = document.getElementById("config-modal-banner");
  const configAddForm = document.getElementById("config-add-form");
  const configAssetName = document.getElementById("config-asset-name");
  const configFundCheckboxes = document.getElementById("config-fund-checkboxes");
  const configMappingsBody = document.getElementById("config-mappings-body");
  const promptsRefreshBtn = document.getElementById("prompts-refresh-btn");
  const promptsStatusBanner = document.getElementById("prompts-status-banner");
  const promptsOpenAddModalBtn = document.getElementById("prompts-open-add-modal-btn");
  const promptsAddModal = document.getElementById("prompts-add-modal");
  const promptsAddCloseBtn = document.getElementById("prompts-add-close-btn");
  const promptsAddCancelBtn = document.getElementById("prompts-add-cancel-btn");
  const promptsModalBanner = document.getElementById("prompts-modal-banner");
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

  function setupModalDialog({ modal, openBtn, closeBtn, cancelBtn, onOpen, onReset }) {
    const reset = () => {
      if (typeof onReset === "function") onReset();
    };
    const open = () => {
      reset();
      if (modal) modal.classList.remove("hidden");
      if (typeof onOpen === "function") onOpen();
    };
    const close = () => {
      if (modal) modal.classList.add("hidden");
      reset();
    };

    if (openBtn) openBtn.addEventListener("click", open);
    if (closeBtn) closeBtn.addEventListener("click", close);
    if (cancelBtn) cancelBtn.addEventListener("click", close);
    if (modal) {
      modal.addEventListener("click", (e) => {
        if (e.target === modal) close();
      });
    }
    document.addEventListener("keydown", (e) => {
      if (
        e.key === "Escape" &&
        modal &&
        !modal.classList.contains("hidden") &&
        (!confirmModal || confirmModal.classList.contains("hidden"))
      ) {
        close();
      }
    });

    return { open, close };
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
    if (!el) return;
    if (!message) {
      el.className = "banner hidden";
      el.textContent = "";
      return;
    }
    el.className = `banner ${type}`;
    el.textContent = message;
  }

  function clearBanner(el) {
    setBanner(el, "", "");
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
    } else if (targetTab === "gold") {
      loadGoldPurchase();
    } else if (targetTab === "prompts") {
      loadPrompts();
    } else if (targetTab === "vehicle-loan") {
      loadVehicleLoan();
    } else if (targetTab === "budget-planner") {
      loadBudgetPlanner();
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
      if (av == null && bv == null) return 0;
      if (av == null) return 1;
      if (bv == null) return -1;
      if (typeof av === "boolean" && typeof bv === "boolean") {
        const cmp = Number(av) - Number(bv);
        return dir === "asc" ? cmp : -cmp;
      }
      if (typeof av === "number" && typeof bv === "number") {
        return dir === "asc" ? av - bv : bv - av;
      }
      const an = typeof av === "string" && /[₹,]/.test(av) ? parseNumericValue(av) : NaN;
      const bn = typeof bv === "string" && /[₹,]/.test(bv) ? parseNumericValue(bv) : NaN;
      if (Number.isFinite(an) && Number.isFinite(bn)) {
        return dir === "asc" ? an - bn : bn - an;
      }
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
      const isTextOrDateAscDefault =
        col === "fund" ||
        col === "typeOfFund" ||
        col === "assetClassType" ||
        col === "purchaseDate" ||
        col === "purchaseMode" ||
        col === "paymentStatus" ||
        col === "paymentDate" ||
        col === "status" ||
        col === "notes" ||
        col === "category" ||
        col === "paymentType" ||
        col === "spendType";
      if (cfg.col === col) {
        cfg.dir = cfg.dir === "desc" ? "asc" : "desc";
      } else {
        cfg.col = col;
        cfg.dir = isTextOrDateAscDefault ? "asc" : "desc";
      }
      if (tbl === "gold") {
        renderGoldEntries();
      } else if (tbl === "updater") {
        renderUpdaterRecords();
      } else if (tbl === "loanPayments") {
        renderVehicleLoanPayments();
      } else if (tbl === "bpSummary") {
        renderBudgetSummary();
      } else if (tbl === "bpDetail") {
        renderBudgetDetails();
      } else {
        renderSummary();
      }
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

    const sortedRecords = sortRows(state.updaterRecords, state.sort.updater);
    sortedRecords.forEach((rec) => {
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
    updateSortIndicators();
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

  const updaterModalCtrl = setupModalDialog({
    modal: updaterAddModal,
    openBtn: updaterOpenAddModalBtn,
    closeBtn: updaterAddCloseBtn,
    cancelBtn: updaterAddCancelBtn,
    onOpen: () => {
      syncUpdaterAddAssetOptions();
      if (updaterAddFund) updaterAddFund.focus();
    },
    onReset: () => {
      if (updaterAddStatus) updaterAddStatus.value = "";
      clearBanner(updaterModalBanner);
    },
  });

  updaterAddForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearBanner(updaterModalBanner);
    const yearMonth = state.updaterPeriod || updaterPeriodSelect.value || currentYearMonth();
    const typeOfFund = updaterAddFund.value;
    const assetClassType = updaterAddAsset.value;
    const rawStatus = updaterAddStatus.value;

    if (!typeOfFund || !assetClassType) {
      setBanner(updaterModalBanner, "error", "Please select both Type of Fund and Asset Class / Type.");
      return;
    }
    if (rawStatus === "" || Number.isNaN(Number(rawStatus)) || !Number.isInteger(Number(rawStatus))) {
      setBanner(updaterModalBanner, "error", "Current Status must be a valid integer.");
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

    setBanner(updaterModalBanner, "info", "Adding financial status record...");
    try {
      const res = await financeFetch("/api/v1/financial-status", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          updaterModalBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Submission failed"}`
        );
        return;
      }
      updaterModalCtrl.close();
      setBanner(
        addStatusBanner,
        "success",
        `Success (HTTP ${res.status}): Added ${typeOfFund} / ${assetClassType} for ${yearMonth}.`
      );
      await loadUpdaterRecords();
      await loadSummary();
    } catch (err) {
      setBanner(updaterModalBanner, "error", `Network error: ${err.message}`);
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

  const configModalCtrl = setupModalDialog({
    modal: configAddModal,
    openBtn: configOpenAddModalBtn,
    closeBtn: configAddCloseBtn,
    cancelBtn: configAddCancelBtn,
    onOpen: () => {
      if (configAssetName) configAssetName.focus();
    },
    onReset: () => {
      if (configAssetName) configAssetName.value = "";
      if (configFundCheckboxes) {
        configFundCheckboxes.querySelectorAll("input[type='checkbox']").forEach((cb) => {
          cb.checked = false;
        });
      }
      clearBanner(configModalBanner);
    },
  });

  configAddForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearBanner(configModalBanner);
    const assetClassType = configAssetName.value.trim();
    const typeOfFunds = [...configFundCheckboxes.querySelectorAll("input[type='checkbox']:checked")].map(
      (cb) => cb.value
    );

    if (!assetClassType) {
      setBanner(configModalBanner, "error", "Please enter an Asset Class / Type name.");
      return;
    }
    if (typeOfFunds.length === 0) {
      setBanner(configModalBanner, "error", "Please select at least one Type of Fund.");
      return;
    }

    setBanner(configModalBanner, "info", "Adding Asset Class / Type mapping...");
    try {
      const res = await financeFetch("/api/v1/financial-status/mappings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ assetClassType, typeOfFunds }),
      });
      const data = await res.json();
      if (!res.ok) {
        setBanner(
          configModalBanner,
          "error",
          `API Error (HTTP ${res.status}): ${data.error || "Creation failed"}`
        );
        return;
      }
      configModalCtrl.close();
      setBanner(
        configStatusBanner,
        "success",
        `Added '${assetClassType}' mapped to ${typeOfFunds.join(", ")}.`
      );
      await Promise.all([loadConfigMappings(), loadMappings(), loadLookups()]);
    } catch (err) {
      setBanner(configModalBanner, "error", `Network error: ${err.message}`);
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

  const promptsModalCtrl = setupModalDialog({
    modal: promptsAddModal,
    openBtn: promptsOpenAddModalBtn,
    closeBtn: promptsAddCloseBtn,
    cancelBtn: promptsAddCancelBtn,
    onOpen: () => {
      if (promptsAddTitle) promptsAddTitle.focus();
    },
    onReset: () => {
      if (promptsAddTitle) promptsAddTitle.value = "";
      if (promptsAddText) promptsAddText.value = "";
      clearBanner(promptsModalBanner);
    },
  });

  if (promptsAddForm) {
    promptsAddForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearBanner(promptsModalBanner);
      const title = promptsAddTitle.value.trim();
      const promptText = promptsAddText.value;
      if (!title || !promptText || !promptText.trim()) {
        setBanner(promptsModalBanner, "error", "Both Prompt Title and Prompt Content are required.");
        return;
      }

      const confirmed = await requestConfirmation({
        title: "Confirm Add Prompt",
        message: `Save new prompt '${title}'?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(promptsModalBanner, "info", "Saving prompt...");
      try {
        const res = await financeFetch("/api/v1/prompts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ title, promptText }),
        });
        const data = await res.json();
        if (!res.ok) {
          setBanner(promptsModalBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        promptsModalCtrl.close();
        setBanner(promptsStatusBanner, "success", `Saved prompt '${data.title}'.`);
        await loadPrompts();
      } catch (err) {
        setBanner(promptsModalBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  // --- Gold Purchase Tab ---
  const goldStatusBanner = document.getElementById("gold-status-banner");
  const goldRefreshBtn = document.getElementById("gold-refresh-btn");
  const goldChartBody = document.getElementById("gold-chart-body");
  const goldChartReadout = document.getElementById("gold-chart-readout");
  const goldSchemeEditBtn = document.getElementById("gold-scheme-edit-btn");
  const goldSchemeSaveBtn = document.getElementById("gold-scheme-save-btn");
  const goldSchemeCancelBtn = document.getElementById("gold-scheme-cancel-btn");
  const goldSchemeIdVal = document.getElementById("gold-scheme-id-val");
  const goldSchemeLocVal = document.getElementById("gold-scheme-loc-val");
  const goldSchemeCodeVal = document.getElementById("gold-scheme-code-val");
  const goldSchemeDateVal = document.getElementById("gold-scheme-date-val");
  const goldSchemeIdInput = document.getElementById("gold-scheme-id-input");
  const goldSchemeLocInput = document.getElementById("gold-scheme-loc-input");
  const goldSchemeCodeInput = document.getElementById("gold-scheme-code-input");
  const goldSchemeDateInput = document.getElementById("gold-scheme-date-input");

  const goldOpenAddModalBtn = document.getElementById("gold-open-add-modal-btn");
  const goldAddModal = document.getElementById("gold-add-modal");
  const goldAddCloseBtn = document.getElementById("gold-add-close-btn");
  const goldAddCancelBtn = document.getElementById("gold-add-cancel-btn");
  const goldModalBanner = document.getElementById("gold-modal-banner");
  const goldAddForm = document.getElementById("gold-add-form");
  const goldAddDate = document.getElementById("gold-add-date");
  const goldAddAmount = document.getElementById("gold-add-amount");
  const goldAddMode = document.getElementById("gold-add-mode");
  const goldAddRate = document.getElementById("gold-add-rate");
  const goldAddWeightPreview = document.getElementById("gold-add-weight-preview");
  const goldAddStatus = document.getElementById("gold-add-status");
  const goldEntriesBody = document.getElementById("gold-entries-body");
  const goldEntriesFoot = document.getElementById("gold-entries-foot");

  const GOLD_MODES = ["CASH", "CREDIT CARD", "UPI-PhonePe", "UPI-Google Pay"];
  const GOLD_STATUSES = ["Confirmed", "Pending", "In-Progress"];

  function computeAutoWeight(amountVal, rateVal) {
    const amt = parseFloat(amountVal);
    const rate = parseFloat(rateVal);
    if (Number.isFinite(amt) && Number.isFinite(rate) && amt > 0 && rate > 0) {
      return (amt / rate).toFixed(4);
    }
    return "";
  }

  function setGoldSchemeEditMode(editing) {
    const vals = [goldSchemeIdVal, goldSchemeLocVal, goldSchemeCodeVal, goldSchemeDateVal];
    const inputs = [goldSchemeIdInput, goldSchemeLocInput, goldSchemeCodeInput, goldSchemeDateInput];
    vals.forEach((el) => el && el.classList.toggle("hidden", editing));
    inputs.forEach((el) => el && el.classList.toggle("hidden", !editing));
    if (goldSchemeEditBtn) goldSchemeEditBtn.classList.toggle("hidden", editing);
    if (goldSchemeSaveBtn) goldSchemeSaveBtn.classList.toggle("hidden", !editing);
    if (goldSchemeCancelBtn) goldSchemeCancelBtn.classList.toggle("hidden", !editing);
  }

  function renderGoldScheme() {
    const s = state.gold.scheme || {};
    if (goldSchemeIdVal) goldSchemeIdVal.textContent = s.schemeId || "--";
    if (goldSchemeLocVal) goldSchemeLocVal.textContent = s.storeLocation || "--";
    if (goldSchemeCodeVal) goldSchemeCodeVal.textContent = s.schemeCode || "--";
    if (goldSchemeDateVal) goldSchemeDateVal.textContent = s.startDate || "--";

    if (goldSchemeIdInput) goldSchemeIdInput.value = s.schemeId || "";
    if (goldSchemeLocInput) goldSchemeLocInput.value = s.storeLocation || "";
    if (goldSchemeCodeInput) goldSchemeCodeInput.value = s.schemeCode || "";
    if (goldSchemeDateInput) goldSchemeDateInput.value = s.startDate || "";
  }

  function statusBadgeClass(status) {
    if (status === "Confirmed") return "status-badge status-confirmed";
    if (status === "Pending") return "status-badge status-pending";
    return "status-badge status-in-progress";
  }

  function renderGoldEntries() {
    if (!goldEntriesBody || !goldEntriesFoot) return;
    goldEntriesBody.innerHTML = "";
    goldEntriesFoot.innerHTML = "";

    const entries = state.gold.entries || [];
    if (entries.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 8;
      td.className = "empty-msg";
      td.textContent = "No gold purchase entries recorded yet.";
      tr.appendChild(td);
      goldEntriesBody.appendChild(tr);
      return;
    }

    const sortedEntries = sortRows(entries, state.sort.gold);
    sortedEntries.forEach((entry, idx) => {
      const tr = document.createElement("tr");
      if (state.gold.editingEntryId === entry.id) {
        let rowWeightManual = true;

        const tdIdx = document.createElement("td");
        tdIdx.textContent = String(idx + 1);

        const tdDate = document.createElement("td");
        const inDate = document.createElement("input");
        inDate.type = "date";
        inDate.value = entry.purchaseDate || "";
        tdDate.appendChild(inDate);

        const tdAmt = document.createElement("td");
        tdAmt.className = "num";
        const inAmt = document.createElement("input");
        inAmt.type = "number";
        inAmt.step = "0.01";
        inAmt.min = "0.01";
        inAmt.value = String(entry.purchaseAmount);
        tdAmt.appendChild(inAmt);

        const tdMode = document.createElement("td");
        const selMode = document.createElement("select");
        GOLD_MODES.forEach((m) => {
          const opt = document.createElement("option");
          opt.value = m;
          opt.textContent = m;
          if (m === entry.purchaseMode) opt.selected = true;
          selMode.appendChild(opt);
        });
        tdMode.appendChild(selMode);

        const tdRate = document.createElement("td");
        tdRate.className = "num";
        const inRate = document.createElement("input");
        inRate.type = "number";
        inRate.step = "0.01";
        inRate.min = "0.01";
        inRate.value = String(entry.goldRate);
        tdRate.appendChild(inRate);

        const tdWeight = document.createElement("td");
        tdWeight.className = "num";
        const weightSpan = document.createElement("span");
        weightSpan.textContent = `${Number(entry.weightGrams).toFixed(4)} g`;
        tdWeight.appendChild(weightSpan);

        const recalcRowWeight = () => {
          const w = computeAutoWeight(inAmt.value, inRate.value);
          weightSpan.textContent = w ? `${w} g` : "0.0000 g";
        };
        inAmt.addEventListener("input", recalcRowWeight);
        inRate.addEventListener("input", recalcRowWeight);

        const tdStatus = document.createElement("td");
        const selStatus = document.createElement("select");
        GOLD_STATUSES.forEach((st) => {
          const opt = document.createElement("option");
          opt.value = st;
          opt.textContent = st;
          if (st === entry.paymentStatus) opt.selected = true;
          selStatus.appendChild(opt);
        });
        tdStatus.appendChild(selStatus);

        const tdAct = document.createElement("td");
        const saveBtn = document.createElement("button");
        saveBtn.type = "button";
        saveBtn.className = "btn btn-sm btn-primary";
        saveBtn.textContent = "Save";
        saveBtn.addEventListener("click", async () => {
          const payload = {
            purchaseDate: inDate.value,
            purchaseAmount: parseFloat(inAmt.value),
            purchaseMode: selMode.value,
            goldRate: parseFloat(inRate.value),
            paymentStatus: selStatus.value,
          };
          if (!payload.purchaseDate || !(payload.purchaseAmount > 0) || !(payload.goldRate > 0)) {
            setBanner(goldStatusBanner, "error", "Please enter a valid Purchase Date, Purchase Amount (> 0), and Gold Rate (> 0).");
            return;
          }
          const confirmed = await requestConfirmation({
            title: "Confirm Update Purchase",
            message: `Save changes to gold purchase #${idx + 1} (${payload.purchaseDate})?`,
            confirmText: "Confirm",
            confirmClass: "btn btn-primary",
          });
          if (!confirmed) return;

          setBanner(goldStatusBanner, "info", "Updating gold purchase...");
          try {
            const res = await financeFetch(`/api/v1/gold-purchase/entries/${entry.id}`, {
              method: "PUT",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
            const data = await parseJsonResponse(res);
            if (!res.ok) {
              setBanner(goldStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Update failed"}`);
              return;
            }
            state.gold.editingEntryId = null;
            setBanner(goldStatusBanner, "success", `Updated gold purchase #${idx + 1}.`);
            await loadGoldPurchase();
          } catch (err) {
            setBanner(goldStatusBanner, "error", `Network error: ${err.message}`);
          }
        });

        const cancelBtn = document.createElement("button");
        cancelBtn.type = "button";
        cancelBtn.className = "btn btn-sm";
        cancelBtn.textContent = "Cancel";
        cancelBtn.style.marginLeft = "6px";
        cancelBtn.addEventListener("click", () => {
          state.gold.editingEntryId = null;
          renderGoldEntries();
        });

        tdAct.append(saveBtn, cancelBtn);
        tr.append(tdIdx, tdDate, tdAmt, tdMode, tdRate, tdWeight, tdStatus, tdAct);
        goldEntriesBody.appendChild(tr);
        return;
      }

      const tdIdx = document.createElement("td");
      tdIdx.textContent = String(idx + 1);

      const tdDate = document.createElement("td");
      tdDate.textContent = entry.purchaseDate;

      const tdAmt = document.createElement("td");
      tdAmt.className = "num";
      tdAmt.textContent = Number(entry.purchaseAmount).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

      const tdMode = document.createElement("td");
      tdMode.textContent = entry.purchaseMode;

      const tdRate = document.createElement("td");
      tdRate.className = "num";
      tdRate.textContent = Number(entry.goldRate).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

      const tdWeight = document.createElement("td");
      tdWeight.className = "num";
      tdWeight.textContent = `${Number(entry.weightGrams).toFixed(4)} g`;

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = statusBadgeClass(entry.paymentStatus);
      badge.textContent = entry.paymentStatus;
      tdStatus.appendChild(badge);

      const tdAct = document.createElement("td");
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", () => {
        state.gold.editingEntryId = entry.id;
        renderGoldEntries();
      });

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn btn-sm btn-danger";
      delBtn.textContent = "Delete";
      delBtn.style.marginLeft = "6px";
      delBtn.addEventListener("click", async () => {
        const confirmed = await requestConfirmation({
          title: "Confirm Delete Purchase",
          message: `Delete gold purchase #${idx + 1} (${entry.purchaseDate}, ${Number(entry.weightGrams).toFixed(4)} g)?`,
          confirmText: "Confirm",
          confirmClass: "btn btn-danger",
        });
        if (!confirmed) return;

        setBanner(goldStatusBanner, "info", "Deleting gold purchase...");
        try {
          const res = await financeFetch(`/api/v1/gold-purchase/entries/${entry.id}`, {
            method: "DELETE",
          });
          const data = await parseJsonResponse(res);
          if (!res.ok) {
            setBanner(goldStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Delete failed"}`);
            return;
          }
          setBanner(goldStatusBanner, "success", `Deleted gold purchase #${idx + 1}.`);
          await loadGoldPurchase();
        } catch (err) {
          setBanner(goldStatusBanner, "error", `Network error: ${err.message}`);
        }
      });

      tdAct.append(editBtn, delBtn);
      tr.append(tdIdx, tdDate, tdAmt, tdMode, tdRate, tdWeight, tdStatus, tdAct);
      goldEntriesBody.appendChild(tr);
    });

    const totals = state.gold.totals || {};
    const footTr = document.createElement("tr");
    footTr.className = "total-row";
    footTr.innerHTML = `
      <td colspan="2"><strong>Total (${entries.length})</strong></td>
      <td class="num"><strong>${Number(totals.totalAmount || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</strong></td>
      <td colspan="2"></td>
      <td class="num"><strong>${Number(totals.totalWeightGrams || 0).toFixed(4)} g</strong></td>
      <td colspan="2"></td>
    `;
    goldEntriesFoot.appendChild(footTr);
    updateSortIndicators();
    renderGoldPurchaseChart();
  }

  function buildGoldChartSeries(entries) {
    const byDate = new Map();
    (entries || []).forEach((entry) => {
      const dateKey = String(entry.purchaseDate || "").trim();
      if (!dateKey) return;
      const amt = Number(entry.purchaseAmount) || 0;
      const wt = Number(entry.weightGrams) || 0;
      if (!byDate.has(dateKey)) {
        byDate.set(dateKey, { date: dateKey, purchaseAmount: 0, weightGrams: 0, count: 0 });
      }
      const bucket = byDate.get(dateKey);
      bucket.purchaseAmount += amt;
      bucket.weightGrams += wt;
      bucket.count += 1;
    });
    return [...byDate.values()]
      .sort((a, b) => a.date.localeCompare(b.date))
      .map((b) => ({
        ...b,
        purchaseAmount: Math.round(b.purchaseAmount * 100) / 100,
        weightGrams: Math.round(b.weightGrams * 10000) / 10000,
        goldRate: b.weightGrams > 0 ? Math.round((b.purchaseAmount / b.weightGrams) * 100) / 100 : 0,
      }));
  }

  function renderGoldPurchaseChart() {
    if (!goldChartBody || !goldChartReadout) return;
    const series = buildGoldChartSeries(state.gold.entries);
    if (!series.length) {
      goldChartReadout.textContent = "No gold purchase data yet.";
      goldChartBody.innerHTML =
        '<div class="chart-empty">No gold purchases recorded yet. Click "+ Add Gold Purchase" to add your first entry and view spending &amp; weight trends.</div>';
      return;
    }

    const W = 720;
    const H = 260;
    const padL = 64;
    const padR = 58;
    const padT = 18;
    const padB = 42;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const maxAmt = Math.max(...series.map((d) => d.purchaseAmount), 1) * 1.15;
    const maxWt = Math.max(...series.map((d) => d.weightGrams), 0.0001) * 1.15;

    const slotW = plotW / series.length;
    const barW = Math.min(44, Math.max(12, slotW * 0.56));
    const xCenter = (i) => padL + slotW * i + slotW / 2;
    const yAmt = (v) => padT + plotH * (1 - v / maxAmt);
    const yWt = (v) => padT + plotH * (1 - v / maxWt);

    const ticks = 4;
    let gridSvg = "";
    for (let t = 0; t <= ticks; t += 1) {
      const frac = t / ticks;
      const y = padT + plotH * (1 - frac);
      const amtVal = Math.round(maxAmt * frac);
      const wtVal = (maxWt * frac).toFixed(2);
      gridSvg += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="var(--chart-grid)" stroke-width="1" />`;
      gridSvg += `<text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#60a5fa" font-size="9">₹${fmtCurrency(amtVal)}</text>`;
      gridSvg += `<text x="${W - padR + 6}" y="${(y + 3).toFixed(1)}" text-anchor="start" fill="#fbbf24" font-size="9">${wtVal}g</text>`;
    }

    const labelStep = series.length > 8 ? Math.ceil(series.length / 6) : 1;
    let barsSvg = "";
    let linePts = [];
    let markersSvg = "";
    let xLabelsSvg = "";
    let hitColsSvg = "";

    series.forEach((pt, i) => {
      const cx = xCenter(i);
      const bx = cx - barW / 2;
      const by = yAmt(pt.purchaseAmount);
      const bh = Math.max(2, padT + plotH - by);
      const wy = yWt(pt.weightGrams);

      barsSvg += `<rect class="gold-bar" data-idx="${i}" x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="rgba(59, 130, 246, 0.78)" />`;
      linePts.push(`${cx.toFixed(1)},${wy.toFixed(1)}`);
      markersSvg += `<circle class="gold-marker" data-idx="${i}" cx="${cx.toFixed(1)}" cy="${wy.toFixed(1)}" r="4.5" fill="#f59e0b" stroke="var(--surface)" stroke-width="1.5" />`;

      if (i % labelStep === 0 || i === series.length - 1) {
        xLabelsSvg += `<text x="${cx.toFixed(1)}" y="${H - 12}" text-anchor="middle" fill="var(--chart-axis)" font-size="9">${pt.date}</text>`;
      }

      const colX = padL + slotW * i;
      hitColsSvg += `<rect class="gold-chart-col" data-idx="${i}" x="${colX.toFixed(1)}" y="${padT}" width="${slotW.toFixed(1)}" height="${plotH}" fill="transparent" />`;
    });

    const lineSvg =
      series.length > 1
        ? `<polyline fill="none" stroke="#f59e0b" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" points="${linePts.join(" ")}" />`
        : "";

    goldChartBody.innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Gold Purchase Amount and Weight chart">
        ${gridSvg}
        ${xLabelsSvg}
        <line id="gold-chart-guide" x1="0" y1="${padT}" x2="0" y2="${padT + plotH}" stroke="#93c5fd" stroke-width="1" stroke-dasharray="3 3" visibility="hidden" />
        ${barsSvg}
        ${lineSvg}
        ${markersSvg}
        ${hitColsSvg}
      </svg>
      <div id="gold-chart-tooltip" class="gold-chart-tooltip hidden"></div>
      <div class="chart-legend">
        <span class="legend-item"><span class="legend-swatch" style="background:#3b82f6"></span>Purchase Amount (₹) — Left Axis</span>
        <span class="legend-item"><span class="legend-swatch" style="background:#f59e0b"></span>Weight Purchased (g) — Right Axis</span>
      </div>
    `;

    goldChartReadout.textContent = "Hover or tap a purchase date to inspect values";

    const svgEl = goldChartBody.querySelector("svg");
    const guideEl = goldChartBody.querySelector("#gold-chart-guide");
    const tooltipEl = goldChartBody.querySelector("#gold-chart-tooltip");

    const showPoint = (i) => {
      const pt = series[i];
      if (!pt || !svgEl || !guideEl || !tooltipEl) return;
      const cx = xCenter(i);
      guideEl.setAttribute("x1", cx.toFixed(1));
      guideEl.setAttribute("x2", cx.toFixed(1));
      guideEl.setAttribute("visibility", "visible");

      const amtText = `₹${pt.purchaseAmount.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
      const wtText = `${pt.weightGrams.toFixed(4)} g`;
      const rateText = `₹${pt.goldRate.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}/g`;

      goldChartReadout.textContent = `${pt.date} → Amount: ${amtText} | Weight: ${wtText} | Rate: ${rateText}`;
      tooltipEl.innerHTML = `
        <div><strong>${pt.date}</strong>${pt.count > 1 ? ` (${pt.count} entries)` : ""}</div>
        <div>Amount: <strong>${amtText}</strong></div>
        <div>Weight: <strong>${wtText}</strong></div>
        <div>Gold Rate: <strong>${rateText}</strong></div>
      `;
      tooltipEl.classList.remove("hidden");

      const pctX = (cx / W) * 100;
      tooltipEl.style.top = "12px";
      if (pctX > 60) {
        tooltipEl.style.left = "auto";
        tooltipEl.style.right = `${Math.max(8, 100 - pctX + 2)}%`;
      } else {
        tooltipEl.style.right = "auto";
        tooltipEl.style.left = `${Math.min(72, pctX + 2)}%`;
      }
    };

    const hideTooltip = () => {
      if (guideEl) guideEl.setAttribute("visibility", "hidden");
      if (tooltipEl) tooltipEl.classList.add("hidden");
    };

    goldChartBody.querySelectorAll(".gold-chart-col").forEach((col) => {
      const idx = Number(col.dataset.idx);
      col.addEventListener("mouseenter", () => showPoint(idx));
      col.addEventListener("click", () => showPoint(idx));
    });
    svgEl.addEventListener("mouseleave", hideTooltip);
  }

  async function loadGoldPurchase() {
    setBanner(goldStatusBanner, "info", "Loading gold purchase details...");
    try {
      const [schemeRes, entriesRes] = await Promise.all([
        financeFetch("/api/v1/gold-purchase/scheme"),
        financeFetch("/api/v1/gold-purchase/entries"),
      ]);
      const schemeData = await parseJsonResponse(schemeRes);
      const entriesData = await parseJsonResponse(entriesRes);
      if (!schemeRes.ok) {
        setBanner(goldStatusBanner, "error", `API Error (HTTP ${schemeRes.status}): ${schemeData.error || "Failed to load scheme"}`);
        return;
      }
      if (!entriesRes.ok) {
        setBanner(goldStatusBanner, "error", `API Error (HTTP ${entriesRes.status}): ${entriesData.error || "Failed to load entries"}`);
        return;
      }
      state.gold.scheme = schemeData;
      state.gold.entries = Array.isArray(entriesData.items) ? entriesData.items : [];
      state.gold.totals = entriesData.totals || { count: 0, totalAmount: 0, totalWeightGrams: 0 };
      renderGoldScheme();
      setGoldSchemeEditMode(false);
      renderGoldEntries();
      clearBanner(goldStatusBanner);
    } catch (err) {
      setBanner(goldStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  if (goldRefreshBtn) {
    goldRefreshBtn.addEventListener("click", loadGoldPurchase);
  }
  if (goldSchemeEditBtn) {
    goldSchemeEditBtn.addEventListener("click", () => setGoldSchemeEditMode(true));
  }
  if (goldSchemeCancelBtn) {
    goldSchemeCancelBtn.addEventListener("click", () => {
      renderGoldScheme();
      setGoldSchemeEditMode(false);
    });
  }
  if (goldSchemeSaveBtn) {
    goldSchemeSaveBtn.addEventListener("click", async () => {
      const payload = {
        schemeId: (goldSchemeIdInput ? goldSchemeIdInput.value : "").trim(),
        storeLocation: (goldSchemeLocInput ? goldSchemeLocInput.value : "").trim(),
        schemeCode: (goldSchemeCodeInput ? goldSchemeCodeInput.value : "").trim(),
        startDate: goldSchemeDateInput ? goldSchemeDateInput.value : "",
      };
      if (!payload.schemeId || !payload.storeLocation || !payload.schemeCode || !payload.startDate) {
        setBanner(goldStatusBanner, "error", "All Scheme Summary fields (Scheme ID, Store Location, Scheme Code, Start Date) are required.");
        return;
      }
      const confirmed = await requestConfirmation({
        title: "Confirm Scheme Summary Update",
        message: `Save Scheme Summary for ${payload.schemeId} (${payload.storeLocation})?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(goldStatusBanner, "info", "Saving scheme summary...");
      try {
        const res = await financeFetch("/api/v1/gold-purchase/scheme", {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(goldStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        state.gold.scheme = data;
        renderGoldScheme();
        setGoldSchemeEditMode(false);
        setBanner(goldStatusBanner, "success", "Saved Scheme Summary.");
      } catch (err) {
        setBanner(goldStatusBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  function syncAddWeightPreview() {
    if (!goldAddWeightPreview || !goldAddAmount || !goldAddRate) return;
    const w = computeAutoWeight(goldAddAmount.value, goldAddRate.value);
    goldAddWeightPreview.textContent = w ? `${w} g` : "0.0000 g";
  }

  function localTodayIsoDate() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function resetGoldAddForm() {
    if (goldAddForm) goldAddForm.reset();
    if (goldAddDate) goldAddDate.value = localTodayIsoDate();
    if (goldAddAmount) goldAddAmount.value = "12000";
    clearBanner(goldModalBanner);
    syncAddWeightPreview();
  }

  const goldModalCtrl = setupModalDialog({
    modal: goldAddModal,
    openBtn: goldOpenAddModalBtn,
    closeBtn: goldAddCloseBtn,
    cancelBtn: goldAddCancelBtn,
    onOpen: () => {
      if (goldAddDate) goldAddDate.focus();
    },
    onReset: resetGoldAddForm,
  });

  if (goldAddAmount && goldAddRate) {
    goldAddAmount.addEventListener("input", syncAddWeightPreview);
    goldAddRate.addEventListener("input", syncAddWeightPreview);
  }

  if (goldAddForm) {
    goldAddForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearBanner(goldModalBanner);
      const payload = {
        purchaseDate: goldAddDate.value,
        purchaseAmount: parseFloat(goldAddAmount.value),
        purchaseMode: goldAddMode.value,
        goldRate: parseFloat(goldAddRate.value),
        paymentStatus: goldAddStatus.value,
      };
      if (!payload.purchaseDate || !(payload.purchaseAmount > 0) || !(payload.goldRate > 0)) {
        setBanner(
          goldModalBanner,
          "error",
          "Please enter a valid Purchase Date, Purchase Amount (> 0), and Gold Rate (> 0)."
        );
        return;
      }
      const previewWeight = computeAutoWeight(payload.purchaseAmount, payload.goldRate) || "0.0000";
      const confirmed = await requestConfirmation({
        title: "Confirm Add Gold Purchase",
        message: `Add gold purchase of ${payload.purchaseAmount} (${previewWeight} g) on ${payload.purchaseDate}?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(goldModalBanner, "info", "Adding gold purchase...");
      try {
        const res = await financeFetch("/api/v1/gold-purchase/entries", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(goldModalBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Create failed"}`);
          return;
        }
        goldModalCtrl.close();
        setBanner(goldStatusBanner, "success", `Added gold purchase (${Number(data.weightGrams).toFixed(4)} g).`);
        await loadGoldPurchase();
      } catch (err) {
        setBanner(goldModalBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  // --- Vehicle Loan Tab ---
  const vehicleLoanEditBtn = document.getElementById("vehicle-loan-edit-btn");
  const vehicleLoanPrintBtn = document.getElementById("vehicle-loan-print-btn");
  const vehicleLoanRefreshBtn = document.getElementById("vehicle-loan-refresh-btn");
  const vehicleLoanStatusBanner = document.getElementById("vehicle-loan-status-banner");
  const vehicleLoanModal = document.getElementById("vehicle-loan-modal");
  const vehicleLoanCloseBtn = document.getElementById("vehicle-loan-close-btn");
  const vehicleLoanCancelBtn = document.getElementById("vehicle-loan-cancel-btn");
  const vehicleLoanModalBanner = document.getElementById("vehicle-loan-modal-banner");
  const vehicleLoanForm = document.getElementById("vehicle-loan-form");

  const vlBorrowerEl = document.getElementById("vl-borrower-name");
  const vlAccountEl = document.getElementById("vl-loan-account-no");
  const vlVehicleEl = document.getElementById("vl-vehicle-details");
  const vlBranchEl = document.getElementById("vl-branch-ifsc");
  const vlSanctionDateEl = document.getElementById("vl-sanction-date");
  const vlSanctionAmtEl = document.getElementById("vl-sanction-amount");
  const vlRateEl = document.getElementById("vl-interest-rate");
  const vlTenureEl = document.getElementById("vl-loan-tenure");
  const vlEmiEl = document.getElementById("vl-monthly-emi");
  const vlFirstEmiDateEl = document.getElementById("vl-first-installment-date");

  const vlInBorrower = document.getElementById("vl-in-borrower");
  const vlInAccount = document.getElementById("vl-in-account");
  const vlInVehicle = document.getElementById("vl-in-vehicle");
  const vlInBranch = document.getElementById("vl-in-branch");
  const vlInSanctionDate = document.getElementById("vl-in-sanction-date");
  const vlInSanctionAmt = document.getElementById("vl-in-sanction-amount");
  const vlInRate = document.getElementById("vl-in-interest-rate");
  const vlInTenure = document.getElementById("vl-in-tenure");
  const vlInEmi = document.getElementById("vl-in-emi");
  const vlInFirstEmiDate = document.getElementById("vl-in-first-emi-date");

  let vehicleLoanCache = {};
  let vehicleLoanPayments = [];
  let editingPaymentId = null;

  const vlCompPrincipalEl = document.getElementById("vl-comp-principal");
  const vlCompInterestEl = document.getElementById("vl-comp-interest");
  const vlCompTotalEl = document.getElementById("vl-comp-total");
  const vlCompTxEl = document.getElementById("vl-comp-tx");
  const vlPendPrincipalEl = document.getElementById("vl-pend-principal");
  const vlPendInterestEl = document.getElementById("vl-pend-interest");
  const vlPendTotalEl = document.getElementById("vl-pend-total");
  const vlPendTxEl = document.getElementById("vl-pend-tx");
  const vlPendWarningEl = document.getElementById("vl-pend-warning");

  const vehicleLoanPaymentsBody = document.getElementById("vehicle-loan-payments-body");
  const vlAddPaymentBtn = document.getElementById("vehicle-loan-add-payment-btn");
  const vlPayModal = document.getElementById("vehicle-loan-payment-modal");
  const vlPayModalTitle = document.getElementById("vl-pay-modal-title");
  const vlPayCloseBtn = document.getElementById("vl-pay-close-btn");
  const vlPayCancelBtn = document.getElementById("vl-pay-cancel-btn");
  const vlPaySaveBtn = document.getElementById("vl-pay-save-btn");
  const vlPayModalBanner = document.getElementById("vl-pay-modal-banner");
  const vlPayForm = document.getElementById("vl-pay-form");
  const vlPayDate = document.getElementById("vl-pay-date");
  const vlPayEmi = document.getElementById("vl-pay-emi");
  const vlPayInterest = document.getElementById("vl-pay-interest");
  const vlPayPrincipal = document.getElementById("vl-pay-principal");
  const vlPayStatus = document.getElementById("vl-pay-status");
  const vlPayNotes = document.getElementById("vl-pay-notes");

  function parseNumericValue(val) {
    if (val === null || val === undefined || val === "") return NaN;
    if (typeof val === "number") return Number.isFinite(val) ? val : NaN;
    const cleaned = String(val).replace(/[₹,%\s]/g, "").trim();
    if (!cleaned) return NaN;
    const num = Number(cleaned);
    return Number.isFinite(num) ? num : NaN;
  }

  function extractLatestAnnualRate(rateVal) {
    if (rateVal === null || rateVal === undefined) return null;
    if (typeof rateVal === "number") return Number.isFinite(rateVal) && rateVal > 0 ? rateVal : null;
    const parts = String(rateVal)
      .split(",")
      .map((p) => parseNumericValue(p))
      .filter((n) => Number.isFinite(n) && n > 0);
    return parts.length ? parts[parts.length - 1] : null;
  }

  function resolveVehicleLoanAnchorYearMonth(loan, payments) {
    const ymPattern = /^(\d{4})-(\d{2})/;
    let anchorYear = null;
    let anchorMonth = null;
    let maxPaymentDate = "";

    (payments || []).forEach((p) => {
      if (!p || p.status !== "Completed") return;
      if (p.interestPayment === null || p.interestPayment === undefined || p.interestPayment === "") return;
      const interestVal = parseNumericValue(p.interestPayment);
      if (!Number.isFinite(interestVal) || !(interestVal > 0)) return;
      const dStr = String(p.paymentDate || "").trim();
      const match = dStr.match(ymPattern);
      if (!match) return;
      if (!maxPaymentDate || dStr > maxPaymentDate) {
        maxPaymentDate = dStr;
        anchorYear = parseInt(match[1], 10);
        anchorMonth = parseInt(match[2], 10);
      }
    });

    if (anchorYear === null || anchorMonth === null) {
      const firstMatch = String((loan && loan.firstInstallmentDate) || "").trim().match(ymPattern);
      if (!firstMatch) return null;
      const firstTotalMonths = parseInt(firstMatch[1], 10) * 12 + (parseInt(firstMatch[2], 10) - 1) - 1;
      anchorYear = Math.floor(firstTotalMonths / 12);
      anchorMonth = (firstTotalMonths % 12) + 1;
    }

    return { anchorYear, anchorMonth };
  }

  function addMonthsToYearMonth10(anchorYear, anchorMonth, offsetMonths) {
    const targetTotalMonths = anchorYear * 12 + (anchorMonth - 1) + offsetMonths;
    const outYear = Math.floor(targetTotalMonths / 12);
    const outMonth = (targetTotalMonths % 12) + 1;
    return `${outYear}-${String(outMonth).padStart(2, "0")}-10`;
  }

  function computeProjectedLastEmiDate(loan, payments, pendingTx) {
    if (!(pendingTx > 0)) return null;
    const anchor = resolveVehicleLoanAnchorYearMonth(loan, payments);
    if (!anchor) return null;
    return addMonthsToYearMonth10(anchor.anchorYear, anchor.anchorMonth, pendingTx);
  }

  function generateProjectedVehicleLoanPayments(loan, payments) {
    const sanctionAmount = parseNumericValue(loan && loan.sanctionAmount);
    const monthlyEmi = parseNumericValue(loan && loan.monthlyEmi);
    const annualRate = extractLatestAnnualRate(loan && loan.interestRate);
    if (!(sanctionAmount > 0) || !(monthlyEmi > 0) || !(annualRate > 0)) return [];

    const completedPrincipal = (payments || [])
      .filter((p) => p && p.status === "Completed")
      .reduce((s, p) => {
        const n = parseNumericValue(p.principalPayment);
        return s + (Number.isFinite(n) ? n : 0);
      }, 0);

    let balance = Math.max(0, sanctionAmount - completedPrincipal);
    if (!(balance > 0.005)) return [];

    const anchor = resolveVehicleLoanAnchorYearMonth(loan, payments);
    if (!anchor) return [];

    const rMonthly = annualRate / 100 / 12;
    const projected = [];
    let idx = 0;

    while (balance > 0.005 && idx < 600) {
      const monthInterestRaw = balance * rMonthly;
      if (monthlyEmi <= monthInterestRaw) break;
      const interestPayment = Math.round(monthInterestRaw * 100) / 100;
      const fullEmi = Math.round(monthlyEmi * 100) / 100;
      let principalPayment;
      let emiAmount;

      if (balance + interestPayment <= fullEmi + 0.005) {
        principalPayment = Math.round(balance * 100) / 100;
        emiAmount = Math.round((principalPayment + interestPayment) * 100) / 100;
        balance = 0;
      } else {
        principalPayment = Math.round((fullEmi - interestPayment) * 100) / 100;
        emiAmount = fullEmi;
        balance = Math.max(0, balance - principalPayment);
      }

      idx += 1;
      projected.push({
        id: null,
        paymentDate: addMonthsToYearMonth10(anchor.anchorYear, anchor.anchorMonth, idx),
        emiAmount,
        interestPayment,
        principalPayment,
        status: "Pending",
        notes: "Future Payment",
        isProjected: true,
        isFirstProjected: idx === 1,
      });
    }

    return projected;
  }

  function computeVehicleLoanMetrics(loan, payments) {
    const completed = (payments || []).filter((p) => p.status === "Completed");
    const completedPrincipal = completed.reduce((s, p) => {
      const n = parseNumericValue(p.principalPayment);
      return s + (Number.isFinite(n) ? n : 0);
    }, 0);
    const completedInterest = completed.reduce((s, p) => {
      const n = parseNumericValue(p.interestPayment);
      return s + (Number.isFinite(n) ? n : 0);
    }, 0);
    const completedTotal = completedPrincipal + completedInterest;
    const completedTx = completed.length;

    const sanctionAmount = parseNumericValue(loan && loan.sanctionAmount);
    const monthlyEmi = parseNumericValue(loan && loan.monthlyEmi);
    const annualRate = extractLatestAnnualRate(loan && loan.interestRate);

    if (!(sanctionAmount > 0)) {
      return {
        completedPrincipal,
        completedInterest,
        completedTotal,
        completedTx,
        pendingPrincipal: null,
        pendingInterest: null,
        pendingTotal: null,
        pendingTx: null,
        pendingLastEmiDate: null,
        warning: null,
      };
    }

    const pendingPrincipal = Math.max(0, sanctionAmount - completedPrincipal);
    if (pendingPrincipal === 0) {
      return {
        completedPrincipal,
        completedInterest,
        completedTotal,
        completedTx,
        pendingPrincipal: 0,
        pendingInterest: 0,
        pendingTotal: 0,
        pendingTx: 0,
        pendingLastEmiDate: null,
        warning: null,
      };
    }

    if (!(monthlyEmi > 0) || !(annualRate > 0)) {
      return {
        completedPrincipal,
        completedInterest,
        completedTotal,
        completedTx,
        pendingPrincipal,
        pendingInterest: null,
        pendingTotal: null,
        pendingTx: null,
        pendingLastEmiDate: null,
        warning: null,
      };
    }

    const rMonthly = annualRate / 100 / 12;
    let balance = pendingPrincipal;
    let pendingInterest = 0;
    let pendingTx = 0;
    let warning = null;

    while (balance > 0.005 && pendingTx < 600) {
      const monthInterest = balance * rMonthly;
      if (monthlyEmi <= monthInterest) {
        return {
          completedPrincipal,
          completedInterest,
          completedTotal,
          completedTx,
          pendingPrincipal,
          pendingInterest: null,
          pendingTotal: null,
          pendingTx: null,
          pendingLastEmiDate: null,
          warning: `Monthly EMI (₹${fmtCurrency(monthlyEmi)}) is less than or equal to monthly interest (₹${fmtCurrency(monthInterest)}) at ${annualRate}% p.a.; remaining tenure cannot converge.`,
        };
      }
      const principalComp = Math.min(balance, monthlyEmi - monthInterest);
      pendingInterest += monthInterest;
      balance -= principalComp;
      pendingTx += 1;
    }

    if (balance > 0.005 && pendingTx >= 600) {
      warning = "Remaining schedule exceeds 600-month cap; showing 600-month estimate.";
    }

    const roundedPendingInterest = Math.round(pendingInterest * 100) / 100;
    const pendingTotal = Math.round((pendingPrincipal + roundedPendingInterest) * 100) / 100;
    const pendingLastEmiDate = computeProjectedLastEmiDate(loan, payments, pendingTx);

    return {
      completedPrincipal,
      completedInterest,
      completedTotal,
      completedTx,
      pendingPrincipal,
      pendingInterest: roundedPendingInterest,
      pendingTotal,
      pendingTx,
      pendingLastEmiDate,
      warning,
    };
  }

  function renderVehicleLoanSummaryMetrics() {
    const m = computeVehicleLoanMetrics(vehicleLoanCache, vehicleLoanPayments);
    const fmtRs = (v) => (v == null ? "--" : `₹${Number(v).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`);
    if (vlCompPrincipalEl) vlCompPrincipalEl.textContent = fmtRs(m.completedPrincipal);
    if (vlCompInterestEl) vlCompInterestEl.textContent = fmtRs(m.completedInterest);
    if (vlCompTotalEl) vlCompTotalEl.textContent = fmtRs(m.completedTotal);
    if (vlCompTxEl) vlCompTxEl.textContent = String(m.completedTx);

    if (vlPendPrincipalEl) vlPendPrincipalEl.textContent = fmtRs(m.pendingPrincipal);
    if (vlPendInterestEl) vlPendInterestEl.textContent = fmtRs(m.pendingInterest);
    if (vlPendTotalEl) vlPendTotalEl.textContent = fmtRs(m.pendingTotal);
    if (vlPendTxEl) {
      if (m.pendingTx == null) {
        vlPendTxEl.textContent = "--";
      } else if (m.pendingTx === 0 || !m.pendingLastEmiDate) {
        vlPendTxEl.textContent = String(m.pendingTx);
      } else {
        vlPendTxEl.textContent = `${m.pendingTx} (Last EMI: ${m.pendingLastEmiDate})`;
      }
    }

    if (vlPendWarningEl) {
      if (m.warning) {
        setBanner(vlPendWarningEl, "warning", m.warning);
      } else {
        clearBanner(vlPendWarningEl);
      }
    }
  }

  function loanPaymentStatusBadgeClass(status) {
    if (status === "Completed") return "status-badge status-confirmed";
    if (status === "Pending") return "status-badge status-pending";
    return "status-badge status-in-progress";
  }

  function renderVehicleLoanPayments() {
    if (!vehicleLoanPaymentsBody) return;
    vehicleLoanPaymentsBody.innerHTML = "";
    const projectedRows = generateProjectedVehicleLoanPayments(vehicleLoanCache, vehicleLoanPayments);
    const combinedRows = [...vehicleLoanPayments, ...projectedRows];
    const sorted = sortRows(combinedRows, state.sort.loanPayments);
    if (sorted.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 8;
      td.className = "empty-msg";
      td.textContent = "No loan payments recorded yet.";
      tr.appendChild(td);
      vehicleLoanPaymentsBody.appendChild(tr);
      updateSortIndicators();
      renderVehicleLoanSummaryMetrics();
      return;
    }

    sorted.forEach((p, idx) => {
      const tr = document.createElement("tr");
      const tdIdx = document.createElement("td");
      tdIdx.textContent = String(idx + 1);

      const tdDate = document.createElement("td");
      tdDate.textContent = p.paymentDate || "--";

      const tdEmi = document.createElement("td");
      tdEmi.className = "num";
      tdEmi.textContent = `₹${Number(p.emiAmount || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdInt = document.createElement("td");
      tdInt.className = "num";
      tdInt.textContent = `₹${Number(p.interestPayment || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdPrin = document.createElement("td");
      tdPrin.className = "num";
      tdPrin.textContent = `₹${Number(p.principalPayment || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = loanPaymentStatusBadgeClass(p.status);
      badge.textContent = p.status;
      tdStatus.appendChild(badge);

      const tdNotes = document.createElement("td");
      tdNotes.textContent = p.notes || "--";

      const tdAct = document.createElement("td");
      if (p.isProjected) {
        if (p.isFirstProjected) {
          const insertBtn = document.createElement("button");
          insertBtn.type = "button";
          insertBtn.className = "btn btn-sm btn-primary";
          insertBtn.textContent = "Insert";
          insertBtn.addEventListener("click", () => {
            openInsertProjectedPaymentModal(p);
          });
          tdAct.appendChild(insertBtn);
        }
      } else {
        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-sm";
        editBtn.textContent = "Edit";
        editBtn.addEventListener("click", () => {
          openEditVehicleLoanPaymentModal(p);
        });

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn btn-sm btn-danger";
        delBtn.textContent = "Delete";
        delBtn.style.marginLeft = "6px";
        delBtn.addEventListener("click", async () => {
          const confirmed = await requestConfirmation({
            title: "Confirm Delete Loan Payment",
            message: `Delete loan payment on ${p.paymentDate} (₹${fmtCurrency(p.emiAmount)})?`,
            confirmText: "Confirm",
            confirmClass: "btn btn-danger",
          });
          if (!confirmed) return;

          setBanner(vehicleLoanStatusBanner, "info", "Deleting loan payment...");
          try {
            const res = await financeFetch(`/api/v1/finance/vehicle-loan/payments/${p.id}`, {
              method: "DELETE",
            });
            const data = await parseJsonResponse(res);
            if (!res.ok) {
              setBanner(vehicleLoanStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Delete failed"}`);
              return;
            }
            vehicleLoanPayments = vehicleLoanPayments.filter((item) => item.id !== p.id);
            renderVehicleLoanPayments();
            setBanner(vehicleLoanStatusBanner, "success", `Deleted loan payment on ${p.paymentDate}.`);
            await loadVehicleLoan();
          } catch (err) {
            setBanner(vehicleLoanStatusBanner, "error", `Network error: ${err.message}`);
          }
        });

        tdAct.append(editBtn, delBtn);
      }
      tr.append(tdIdx, tdDate, tdEmi, tdInt, tdPrin, tdStatus, tdNotes, tdAct);
      vehicleLoanPaymentsBody.appendChild(tr);
    });
    updateSortIndicators();
    renderVehicleLoanSummaryMetrics();
  }

  function resetVehicleLoanPaymentForm() {
    editingPaymentId = null;
    if (vlPayForm) vlPayForm.reset();
    if (vlPayModalTitle) vlPayModalTitle.textContent = "Add Loan Payment Details";
    if (vlPaySaveBtn) vlPaySaveBtn.textContent = "+ Save Payment";
    if (vlPayDate) vlPayDate.value = localTodayIsoDate();
    if (vlPayEmi) {
      const emiVal = vehicleLoanCache && vehicleLoanCache.monthlyEmi;
      vlPayEmi.value = emiVal != null && Number(emiVal) > 0 ? String(emiVal) : "";
    }
    if (vlPayStatus) vlPayStatus.value = "Completed";
    clearBanner(vlPayModalBanner);
  }

  function computeVehicleLoanInterest(emiVal, principalVal) {
    const emi = parseNumericValue(emiVal);
    const principal = parseNumericValue(principalVal);
    if (!Number.isFinite(emi) || !(emi > 0) || !Number.isFinite(principal) || principal < 0) {
      return null;
    }
    return Math.max(0, Math.round((emi - principal) * 100) / 100).toFixed(2);
  }

  function autoComputeVehicleLoanInterest() {
    if (!vlPayEmi || !vlPayPrincipal || !vlPayInterest) return;
    const computed = computeVehicleLoanInterest(vlPayEmi.value, vlPayPrincipal.value);
    if (computed !== null) {
      vlPayInterest.value = computed;
    }
  }

  if (vlPayEmi) {
    vlPayEmi.addEventListener("input", autoComputeVehicleLoanInterest);
  }
  if (vlPayPrincipal) {
    vlPayPrincipal.addEventListener("input", autoComputeVehicleLoanInterest);
  }

  function openInsertProjectedPaymentModal(payment) {
    vlPayModalCtrl.open();
    editingPaymentId = null;
    if (vlPayModalTitle) vlPayModalTitle.textContent = "Insert Loan Payment Details";
    if (vlPaySaveBtn) vlPaySaveBtn.textContent = "+ Save Payment";
    if (vlPayDate) vlPayDate.value = payment.paymentDate || "";
    if (vlPayEmi) vlPayEmi.value = payment.emiAmount != null ? Number(payment.emiAmount).toFixed(2) : "";
    if (vlPayPrincipal) vlPayPrincipal.value = payment.principalPayment != null ? Number(payment.principalPayment).toFixed(2) : "";
    if (vlPayInterest) vlPayInterest.value = payment.interestPayment != null ? Number(payment.interestPayment).toFixed(2) : "";
    if (vlPayStatus) vlPayStatus.value = "Completed";
    if (vlPayNotes) vlPayNotes.value = "";
  }

  function openEditVehicleLoanPaymentModal(payment) {
    vlPayModalCtrl.open();
    editingPaymentId = payment.id;
    if (vlPayModalTitle) vlPayModalTitle.textContent = "Edit Loan Payment Details";
    if (vlPaySaveBtn) vlPaySaveBtn.textContent = "Save Changes";
    if (vlPayDate) vlPayDate.value = payment.paymentDate || "";
    if (vlPayEmi) vlPayEmi.value = payment.emiAmount != null ? String(payment.emiAmount) : "";
    if (vlPayInterest) vlPayInterest.value = payment.interestPayment != null ? String(payment.interestPayment) : "";
    if (vlPayPrincipal) vlPayPrincipal.value = payment.principalPayment != null ? String(payment.principalPayment) : "";
    if (vlPayStatus) vlPayStatus.value = payment.status || "Completed";
    if (vlPayNotes) vlPayNotes.value = payment.notes || "";
  }

  const vlPayModalCtrl = setupModalDialog({
    modal: vlPayModal,
    openBtn: vlAddPaymentBtn,
    closeBtn: vlPayCloseBtn,
    cancelBtn: vlPayCancelBtn,
    onOpen: () => {
      if (vlPayDate) vlPayDate.focus();
    },
    onReset: resetVehicleLoanPaymentForm,
  });

  if (vlPayForm) {
    vlPayForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearBanner(vlPayModalBanner);
      const payload = {
        paymentDate: vlPayDate ? vlPayDate.value : "",
        emiAmount: parseFloat(vlPayEmi ? vlPayEmi.value : ""),
        interestPayment: parseFloat(vlPayInterest ? vlPayInterest.value : ""),
        principalPayment: parseFloat(vlPayPrincipal ? vlPayPrincipal.value : ""),
        status: vlPayStatus ? vlPayStatus.value : "",
        notes: (vlPayNotes ? vlPayNotes.value : "").trim(),
      };
      if (
        !payload.paymentDate ||
        !(payload.emiAmount > 0) ||
        !(payload.interestPayment >= 0) ||
        !(payload.principalPayment >= 0) ||
        !payload.status
      ) {
        setBanner(vlPayModalBanner, "error", "Please enter valid Payment Date, positive EMI Amount, non-negative Interest/Principal payments, and Status.");
        return;
      }

      const isEdit = editingPaymentId !== null;
      const confirmed = await requestConfirmation({
        title: isEdit ? "Confirm Update Loan Payment" : "Confirm Add Loan Payment",
        message: `${isEdit ? "Update" : "Save"} loan payment of ₹${fmtCurrency(payload.emiAmount)} on ${payload.paymentDate} (${payload.status})?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(vlPayModalBanner, "info", isEdit ? "Updating loan payment..." : "Saving loan payment...");
      try {
        const url = isEdit
          ? `/api/v1/finance/vehicle-loan/payments/${editingPaymentId}`
          : "/api/v1/finance/vehicle-loan/payments";
        const res = await financeFetch(url, {
          method: isEdit ? "PUT" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(vlPayModalBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        if (isEdit) {
          vehicleLoanPayments = vehicleLoanPayments.map((item) => (item.id === data.id ? data : item));
        } else {
          vehicleLoanPayments = [...vehicleLoanPayments, data];
        }
        renderVehicleLoanPayments();
        vlPayModalCtrl.close();
        setBanner(
          vehicleLoanStatusBanner,
          "success",
          `${isEdit ? "Updated" : "Saved"} loan payment for ${data.paymentDate}.`
        );
        await loadVehicleLoan();
      } catch (err) {
        setBanner(vlPayModalBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  function renderVehicleLoan(data) {
    const d = data || {};
    vehicleLoanCache = d;
    if (vlBorrowerEl) vlBorrowerEl.textContent = d.borrowerName || "--";
    if (vlAccountEl) vlAccountEl.textContent = d.loanAccountNo || "--";
    if (vlVehicleEl) vlVehicleEl.textContent = d.vehicleDetails || "--";
    if (vlBranchEl) vlBranchEl.textContent = d.branchIfsc || "--";
    if (vlSanctionDateEl) vlSanctionDateEl.textContent = d.sanctionDate || "--";
    if (vlSanctionAmtEl) vlSanctionAmtEl.textContent = d.sanctionAmount != null ? `₹${fmtCurrency(d.sanctionAmount)}` : "--";
    if (vlRateEl) {
      if (d.interestRate == null || d.interestRate === "") {
        vlRateEl.textContent = "--";
      } else if (typeof d.interestRate === "number") {
        vlRateEl.textContent = `${Number(d.interestRate).toFixed(2)}%`;
      } else {
        vlRateEl.textContent = String(d.interestRate);
      }
    }
    if (vlTenureEl) vlTenureEl.textContent = d.loanTenure || "--";
    if (vlEmiEl) vlEmiEl.textContent = d.monthlyEmi != null ? `₹${fmtCurrency(d.monthlyEmi)}` : "--";
    if (vlFirstEmiDateEl) vlFirstEmiDateEl.textContent = d.firstInstallmentDate || "--";
    renderVehicleLoanSummaryMetrics();
  }

  function populateVehicleLoanForm() {
    const d = vehicleLoanCache || {};
    if (vlInBorrower) vlInBorrower.value = d.borrowerName || "";
    if (vlInAccount) vlInAccount.value = d.loanAccountNo || "";
    if (vlInVehicle) vlInVehicle.value = d.vehicleDetails || "";
    if (vlInBranch) vlInBranch.value = d.branchIfsc || "";
    if (vlInSanctionDate) vlInSanctionDate.value = d.sanctionDate || "";
    if (vlInSanctionAmt) vlInSanctionAmt.value = d.sanctionAmount != null ? String(d.sanctionAmount) : "";
    if (vlInRate) vlInRate.value = d.interestRate != null ? String(d.interestRate) : "";
    if (vlInTenure) vlInTenure.value = d.loanTenure || "";
    if (vlInEmi) vlInEmi.value = d.monthlyEmi != null ? String(d.monthlyEmi) : "";
    if (vlInFirstEmiDate) vlInFirstEmiDate.value = d.firstInstallmentDate || "";
    clearBanner(vehicleLoanModalBanner);
  }

  async function loadVehicleLoan() {
    setBanner(vehicleLoanStatusBanner, "info", "Loading vehicle loan details...");
    try {
      const [loanRes, payRes] = await Promise.all([
        financeFetch("/api/v1/finance/vehicle-loan"),
        financeFetch("/api/v1/finance/vehicle-loan/payments"),
      ]);
      const loanData = await parseJsonResponse(loanRes);
      const payData = await parseJsonResponse(payRes);
      if (!loanRes.ok) {
        setBanner(vehicleLoanStatusBanner, "error", `API Error (HTTP ${loanRes.status}): ${loanData.error || "Failed to load vehicle loan"}`);
        return;
      }
      if (!payRes.ok) {
        setBanner(vehicleLoanStatusBanner, "error", `API Error (HTTP ${payRes.status}): ${payData.error || "Failed to load loan payments"}`);
        return;
      }
      renderVehicleLoan(loanData);
      vehicleLoanPayments = Array.isArray(payData.items) ? payData.items : [];
      renderVehicleLoanPayments();
      clearBanner(vehicleLoanStatusBanner);
    } catch (err) {
      setBanner(vehicleLoanStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  const vehicleLoanModalCtrl = setupModalDialog({
    modal: vehicleLoanModal,
    openBtn: vehicleLoanEditBtn,
    closeBtn: vehicleLoanCloseBtn,
    cancelBtn: vehicleLoanCancelBtn,
    onOpen: () => {
      populateVehicleLoanForm();
      if (vlInBorrower) vlInBorrower.focus();
    },
    onReset: populateVehicleLoanForm,
  });

  if (vehicleLoanPrintBtn) {
    vehicleLoanPrintBtn.addEventListener("click", () => {
      window.print();
    });
  }

  if (vehicleLoanRefreshBtn) {
    vehicleLoanRefreshBtn.addEventListener("click", loadVehicleLoan);
  }

  if (vehicleLoanForm) {
    vehicleLoanForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearBanner(vehicleLoanModalBanner);
      const payload = {
        borrowerName: (vlInBorrower ? vlInBorrower.value : "").trim(),
        loanAccountNo: (vlInAccount ? vlInAccount.value : "").trim(),
        vehicleDetails: (vlInVehicle ? vlInVehicle.value : "").trim(),
        branchIfsc: (vlInBranch ? vlInBranch.value : "").trim(),
        sanctionDate: vlInSanctionDate ? vlInSanctionDate.value : "",
        sanctionAmount: parseFloat(vlInSanctionAmt ? vlInSanctionAmt.value : ""),
        interestRate: (vlInRate ? vlInRate.value : "").trim(),
        loanTenure: (vlInTenure ? vlInTenure.value : "").trim(),
        monthlyEmi: parseFloat(vlInEmi ? vlInEmi.value : ""),
        firstInstallmentDate: vlInFirstEmiDate ? vlInFirstEmiDate.value : "",
      };
      if (
        !payload.borrowerName ||
        !payload.loanAccountNo ||
        !payload.vehicleDetails ||
        !payload.branchIfsc ||
        !payload.sanctionDate ||
        !(payload.sanctionAmount > 0) ||
        !(extractLatestAnnualRate(payload.interestRate) > 0) ||
        !payload.loanTenure ||
        !(payload.monthlyEmi > 0) ||
        !payload.firstInstallmentDate
      ) {
        setBanner(vehicleLoanModalBanner, "error", "All 10 Vehicle Loan fields are required with positive numeric amounts/rate.");
        return;
      }

      const confirmed = await requestConfirmation({
        title: "Confirm Save Vehicle Loan",
        message: `Save Vehicle Loan details for ${payload.borrowerName} (${payload.vehicleDetails})?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(vehicleLoanModalBanner, "info", "Saving vehicle loan details...");
      try {
        const res = await financeFetch("/api/v1/finance/vehicle-loan", {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(vehicleLoanModalBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        renderVehicleLoan(data);
        vehicleLoanModalCtrl.close();
        setBanner(vehicleLoanStatusBanner, "success", "Saved Vehicle Loan details.");
      } catch (err) {
        setBanner(vehicleLoanModalBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  // --- Budget Planner Tab ---
  const bpPeriodSelect = document.getElementById("bp-period-select");
  const bpCloneBtn = document.getElementById("bp-clone-btn");
  const bpAddBtn = document.getElementById("bp-add-btn");
  const bpRefreshBtn = document.getElementById("bp-refresh-btn");
  const bpStatusBanner = document.getElementById("bp-status-banner");
  const bpSummaryBody = document.getElementById("bp-summary-body");
  const bpSummaryFoot = document.getElementById("bp-summary-foot");
  const bpDetailBody = document.getElementById("bp-detail-body");

  const bpModal = document.getElementById("bp-modal");
  const bpModalTitle = document.getElementById("bp-modal-title");
  const bpCloseBtn = document.getElementById("bp-close-btn");
  const bpCancelBtn = document.getElementById("bp-cancel-btn");
  const bpModalBanner = document.getElementById("bp-modal-banner");
  const bpForm = document.getElementById("bp-form");
  const bpSaveBtn = document.getElementById("bp-save-btn");
  const bpInCategory = document.getElementById("bp-in-category");
  const bpInDefault = document.getElementById("bp-in-default");
  const bpInTotal = document.getElementById("bp-in-total");
  const bpInPaid = document.getElementById("bp-in-paid");
  const bpInPending = document.getElementById("bp-in-pending");
  const bpInPaymentType = document.getElementById("bp-in-payment-type");
  const bpInSpendType = document.getElementById("bp-in-spend-type");

  let budgetPlannerItems = [];
  let editingBudgetItemId = null;

  function getBudgetPlannerPeriodOptions(refDate = new Date()) {
    const monthNames = [
      "January", "February", "March", "April", "May", "June",
      "July", "August", "September", "October", "November", "December",
    ];
    const y1 = refDate.getFullYear();
    const m1 = refDate.getMonth();
    const nextDate = new Date(y1, m1 + 1, 1);
    const y2 = nextDate.getFullYear();
    const m2 = nextDate.getMonth();
    return [
      { value: `${y1}-${String(m1 + 1).padStart(2, "0")}`, label: `${monthNames[m1]} ${y1}` },
      { value: `${y2}-${String(m2 + 1).padStart(2, "0")}`, label: `${monthNames[m2]} ${y2}` },
    ];
  }

  function initBudgetPlannerPeriods() {
    if (!bpPeriodSelect || bpPeriodSelect.options.length > 0) return;
    const opts = getBudgetPlannerPeriodOptions();
    opts.forEach((opt) => {
      const el = document.createElement("option");
      el.value = opt.value;
      el.textContent = opt.label;
      bpPeriodSelect.appendChild(el);
    });
    bpPeriodSelect.value = opts[0].value;
  }

  function computeBudgetSummaryRows(items) {
    const groups = new Map();
    (items || []).forEach((item) => {
      const key = item.paymentType || "Other";
      if (!groups.has(key)) {
        groups.set(key, { paymentType: key, totalAmount: 0, paidAmount: 0, pendingAmount: 0 });
      }
      const g = groups.get(key);
      g.totalAmount = Math.round((g.totalAmount + Number(item.totalAmount || 0)) * 100) / 100;
      g.paidAmount = Math.round((g.paidAmount + Number(item.paidAmount || 0)) * 100) / 100;
      g.pendingAmount = Math.round((g.pendingAmount + Number(item.pendingAmount || 0)) * 100) / 100;
    });
    return Array.from(groups.values());
  }

  function createPendingBadgeCell(pendingVal) {
    const td = document.createElement("td");
    td.className = "num";
    const val = Number(pendingVal || 0);
    const badge = document.createElement("span");
    badge.className = val > 0 ? "bp-pending-due" : "bp-pending-settled";
    badge.textContent = `₹${val.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    td.appendChild(badge);
    return td;
  }

  function renderBudgetSummary() {
    if (!bpSummaryBody) return;
    bpSummaryBody.innerHTML = "";
    if (bpSummaryFoot) bpSummaryFoot.innerHTML = "";
    const summaryRows = sortRows(computeBudgetSummaryRows(budgetPlannerItems), state.sort.bpSummary);
    let grandTotal = 0;
    let grandPaid = 0;
    let grandPending = 0;

    if (summaryRows.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 4;
      td.className = "empty-msg";
      td.textContent = "No budget items recorded for this period yet.";
      tr.appendChild(td);
      bpSummaryBody.appendChild(tr);
    } else {
      summaryRows.forEach((row) => {
        grandTotal = Math.round((grandTotal + Number(row.totalAmount || 0)) * 100) / 100;
        grandPaid = Math.round((grandPaid + Number(row.paidAmount || 0)) * 100) / 100;
        grandPending = Math.round((grandPending + Number(row.pendingAmount || 0)) * 100) / 100;

        const tr = document.createElement("tr");
        const tdType = document.createElement("td");
        tdType.textContent = row.paymentType;

        const tdTotal = document.createElement("td");
        tdTotal.className = "num";
        tdTotal.textContent = `₹${Number(row.totalAmount).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

        const tdPaid = document.createElement("td");
        tdPaid.className = "num";
        tdPaid.textContent = `₹${Number(row.paidAmount).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

        const tdPending = createPendingBadgeCell(row.pendingAmount);
        tr.append(tdType, tdTotal, tdPaid, tdPending);
        bpSummaryBody.appendChild(tr);
      });
    }

    if (bpSummaryFoot) {
      const trFoot = document.createElement("tr");
      trFoot.className = "bp-summary-total-row";
      const tdLabel = document.createElement("td");
      tdLabel.textContent = "Total";

      const tdGrandTotal = document.createElement("td");
      tdGrandTotal.className = "num";
      tdGrandTotal.textContent = `₹${grandTotal.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdGrandPaid = document.createElement("td");
      tdGrandPaid.className = "num";
      tdGrandPaid.textContent = `₹${grandPaid.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdGrandPending = createPendingBadgeCell(grandPending);
      trFoot.append(tdLabel, tdGrandTotal, tdGrandPaid, tdGrandPending);
      bpSummaryFoot.appendChild(trFoot);
    }
    updateSortIndicators();
  }

  function renderBudgetDetails() {
    if (!bpDetailBody) return;
    bpDetailBody.innerHTML = "";
    const sorted = sortRows(budgetPlannerItems, state.sort.bpDetail);
    if (sorted.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 9;
      td.className = "empty-msg";
      td.textContent = "No budget items recorded for this period yet.";
      tr.appendChild(td);
      bpDetailBody.appendChild(tr);
      renderBudgetSummary();
      updateSortIndicators();
      return;
    }

    sorted.forEach((item, idx) => {
      const tr = document.createElement("tr");
      const tdIdx = document.createElement("td");
      tdIdx.textContent = String(idx + 1);

      const tdCat = document.createElement("td");
      tdCat.textContent = item.category || "";

      const tdDef = document.createElement("td");
      const defWrap = document.createElement("label");
      defWrap.style.cssText = "display:inline-flex;align-items:center;gap:6px;";
      const defChk = document.createElement("input");
      defChk.type = "checkbox";
      defChk.checked = Boolean(item.isDefault);
      defChk.disabled = true;
      const defTxt = document.createElement("span");
      defTxt.textContent = item.isDefault ? "Yes" : "No";
      defWrap.append(defChk, defTxt);
      tdDef.appendChild(defWrap);

      const tdTotal = document.createElement("td");
      tdTotal.className = "num";
      tdTotal.textContent = `₹${Number(item.totalAmount || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdPaid = document.createElement("td");
      tdPaid.className = "num";
      tdPaid.textContent = `₹${Number(item.paidAmount || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      const tdPending = createPendingBadgeCell(item.pendingAmount);

      const tdPayType = document.createElement("td");
      tdPayType.textContent = item.paymentType || "";

      const tdSpendType = document.createElement("td");
      tdSpendType.textContent = item.spendType || "";

      const tdAct = document.createElement("td");
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", () => {
        openEditBudgetItemModal(item);
      });

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn btn-sm btn-danger";
      delBtn.textContent = "Delete";
      delBtn.style.marginLeft = "6px";
      delBtn.addEventListener("click", async () => {
        const confirmed = await requestConfirmation({
          title: "Confirm Delete Budget Item",
          message: `Delete "${item.category}" (₹${fmtCurrency(item.totalAmount)}) from ${item.plannerPeriod}?`,
          confirmText: "Confirm",
          confirmClass: "btn btn-danger",
        });
        if (!confirmed) return;

        setBanner(bpStatusBanner, "info", "Deleting budget item...");
        try {
          const res = await financeFetch(`/api/v1/finance/budget-planner/${item.id}`, {
            method: "DELETE",
          });
          const data = await parseJsonResponse(res);
          if (!res.ok) {
            setBanner(bpStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Delete failed"}`);
            return;
          }
          budgetPlannerItems = budgetPlannerItems.filter((x) => x.id !== item.id);
          renderBudgetDetails();
          setBanner(bpStatusBanner, "success", `Deleted "${item.category}".`);
        } catch (err) {
          setBanner(bpStatusBanner, "error", `Network error: ${err.message}`);
        }
      });

      tdAct.append(editBtn, delBtn);
      tr.append(tdIdx, tdCat, tdDef, tdTotal, tdPaid, tdPending, tdPayType, tdSpendType, tdAct);
      bpDetailBody.appendChild(tr);
    });
    renderBudgetSummary();
    updateSortIndicators();
  }

  function updateBudgetModalPending() {
    if (!bpInTotal || !bpInPaid || !bpInPending) return;
    const total = parseNumericValue(bpInTotal.value);
    const paid = parseNumericValue(bpInPaid.value);
    if (Number.isFinite(total) && total >= 0 && Number.isFinite(paid) && paid >= 0) {
      bpInPending.value = (Math.round((total - paid) * 100) / 100).toFixed(2);
    } else {
      bpInPending.value = "--";
    }
  }

  if (bpInTotal) bpInTotal.addEventListener("input", updateBudgetModalPending);
  if (bpInPaid) bpInPaid.addEventListener("input", updateBudgetModalPending);

  function resetBudgetModalForm() {
    editingBudgetItemId = null;
    if (bpForm) bpForm.reset();
    if (bpModalTitle) bpModalTitle.textContent = "Add Budget Item";
    if (bpSaveBtn) bpSaveBtn.textContent = "+ Save Budget Item";
    if (bpInDefault) bpInDefault.checked = false;
    if (bpInPaid) bpInPaid.value = "0";
    if (bpInPending) bpInPending.value = "0.00";
    clearBanner(bpModalBanner);
  }

  function openEditBudgetItemModal(item) {
    bpModalCtrl.open();
    editingBudgetItemId = item.id;
    if (bpModalTitle) bpModalTitle.textContent = "Edit Budget Item";
    if (bpSaveBtn) bpSaveBtn.textContent = "Save Changes";
    if (bpInCategory) bpInCategory.value = item.category || "";
    if (bpInDefault) bpInDefault.checked = Boolean(item.isDefault);
    if (bpInTotal) bpInTotal.value = item.totalAmount != null ? String(item.totalAmount) : "";
    if (bpInPaid) bpInPaid.value = item.paidAmount != null ? String(item.paidAmount) : "0";
    if (bpInPaymentType) bpInPaymentType.value = item.paymentType || "Online Transaction";
    if (bpInSpendType) bpInSpendType.value = item.spendType || "Expense";
    updateBudgetModalPending();
  }

  const bpModalCtrl = setupModalDialog({
    modal: bpModal,
    openBtn: bpAddBtn,
    closeBtn: bpCloseBtn,
    cancelBtn: bpCancelBtn,
    onOpen: () => {
      if (bpInCategory) bpInCategory.focus();
    },
    onReset: resetBudgetModalForm,
  });

  async function loadBudgetPlanner() {
    initBudgetPlannerPeriods();
    const period = bpPeriodSelect ? bpPeriodSelect.value : "";
    setBanner(bpStatusBanner, "info", "Loading budget planner...");
    try {
      const res = await financeFetch(`/api/v1/finance/budget-planner?period=${encodeURIComponent(period)}`);
      const data = await parseJsonResponse(res);
      if (!res.ok) {
        setBanner(bpStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Failed to load budget planner"}`);
        return;
      }
      budgetPlannerItems = Array.isArray(data.items) ? data.items : [];
      renderBudgetDetails();
      clearBanner(bpStatusBanner);
    } catch (err) {
      setBanner(bpStatusBanner, "error", `Network error: ${err.message}`);
    }
  }

  if (bpPeriodSelect) {
    bpPeriodSelect.addEventListener("change", loadBudgetPlanner);
  }
  if (bpRefreshBtn) {
    bpRefreshBtn.addEventListener("click", loadBudgetPlanner);
  }
  if (bpCloneBtn) {
    bpCloneBtn.addEventListener("click", async () => {
      initBudgetPlannerPeriods();
      const sourcePeriod = bpPeriodSelect ? bpPeriodSelect.value : "";
      if (!sourcePeriod) return;
      const confirmed = await requestConfirmation({
        title: "Confirm Clone Budget",
        message: `Clone missing budget items from ${sourcePeriod} into the next month (Default items keep Total, non-Default items start at ₹0.00, Paid reset to ₹0.00)?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(bpStatusBanner, "info", "Cloning budget items to next month...");
      try {
        const res = await financeFetch("/api/v1/finance/budget-planner/clone", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ sourcePeriod }),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(bpStatusBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Clone failed"}`);
          return;
        }
        setBanner(
          bpStatusBanner,
          "success",
          `Cloned ${data.clonedCount} item(s) to ${data.targetPeriod} (skipped ${data.skippedCount} duplicate(s)).`,
        );
      } catch (err) {
        setBanner(bpStatusBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  if (bpForm) {
    bpForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearBanner(bpModalBanner);
      initBudgetPlannerPeriods();
      const payload = {
        plannerPeriod: bpPeriodSelect ? bpPeriodSelect.value : "",
        category: (bpInCategory ? bpInCategory.value : "").trim(),
        isDefault: Boolean(bpInDefault && bpInDefault.checked),
        totalAmount: parseFloat(bpInTotal ? bpInTotal.value : ""),
        paidAmount: parseFloat(bpInPaid ? bpInPaid.value : ""),
        paymentType: bpInPaymentType ? bpInPaymentType.value : "",
        spendType: bpInSpendType ? bpInSpendType.value : "",
      };
      if (
        !payload.plannerPeriod ||
        !payload.category ||
        !(payload.totalAmount >= 0) ||
        !(payload.paidAmount >= 0) ||
        !payload.paymentType ||
        !payload.spendType
      ) {
        setBanner(bpModalBanner, "error", "Please enter Category, non-negative Total and Paid amounts, Type of Payment, and Type of Spend.");
        return;
      }

      const isEdit = editingBudgetItemId !== null;
      const confirmed = await requestConfirmation({
        title: isEdit ? "Confirm Update Budget Item" : "Confirm Add Budget Item",
        message: `${isEdit ? "Update" : "Save"} "${payload.category}" (₹${fmtCurrency(payload.totalAmount)}) for ${payload.plannerPeriod}?`,
        confirmText: "Confirm",
        confirmClass: "btn btn-primary",
      });
      if (!confirmed) return;

      setBanner(bpModalBanner, "info", isEdit ? "Updating budget item..." : "Saving budget item...");
      try {
        const url = isEdit
          ? `/api/v1/finance/budget-planner/${editingBudgetItemId}`
          : "/api/v1/finance/budget-planner";
        const res = await financeFetch(url, {
          method: isEdit ? "PUT" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await parseJsonResponse(res);
        if (!res.ok) {
          setBanner(bpModalBanner, "error", `API Error (HTTP ${res.status}): ${data.error || "Save failed"}`);
          return;
        }
        bpModalCtrl.close();
        setBanner(bpStatusBanner, "success", isEdit ? `Updated "${data.category}".` : `Added "${data.category}".`);
        await loadBudgetPlanner();
      } catch (err) {
        setBanner(bpModalBanner, "error", `Network error: ${err.message}`);
      }
    });
  }

  // Initial load
  initTheme();
  loadSummary();
})();
