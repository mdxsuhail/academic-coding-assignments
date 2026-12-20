(() => {
  "use strict";

  const PAGE_META = {
    "ohms-law": {
      title: "Ohm's Law",
      subtitle: "Solve V = I × R for current, voltage, or resistance with instant power output.",
      formula: "V = I × R",
    },
    resistors: {
      title: "Resistor Combinations",
      subtitle: "Compute equivalent resistance for two or more resistors in series or parallel.",
      formula: "R_s = ΣR  |  1/R_p = Σ(1/R)",
    },
    "time-period": {
      title: "Signal Time Period",
      subtitle: "Convert signal frequency in Hz to time period across s, ms, µs, and ns.",
      formula: "T = 1 / f",
    },
    "duty-cycle": {
      title: "Duty Cycle",
      subtitle: "Calculate pulse duty cycle, OFF time, and frequency with a live waveform preview.",
      formula: "D = (T_on / T) × 100%",
    },
    pwm: {
      title: "PWM Average Output Voltage",
      subtitle: "Find the average DC voltage of an ideal PWM signal switching from 0 V to V_s.",
      formula: "V_avg = V_s × (D / 100)",
    },
    "logic-gates": {
      title: "Digital Logic Gates",
      subtitle: "Evaluate NOT, AND, OR, XOR, NAND, NOR, and XNOR with live truth tables.",
      formula: "Y = f(A, B)",
    },
    components: {
      title: "Component Dictionary",
      subtitle: "Search the Python backend's electronics reference dictionary.",
      formula: "Lookup: O(1) dict",
    },
    history: {
      title: "Calculation History",
      subtitle: "Persisted in history/calculation_history.json and history/calculation_history.txt.",
      formula: "Auto-saved",
    },
  };

  const state = {
    ohmsMode: "current",
    resistorMode: "series",
    resistors: [100, 220],
    gate: "XOR",
    bitA: 1,
    bitB: 0,
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text == null ? "" : String(text);
    return div.innerHTML;
  }

  function formatCompact(val) {
    if (!Number.isFinite(val)) return "—";
    if (val === 0) return "0";
    const abs = Math.abs(val);
    if (abs >= 1e6 || abs < 1e-4) return val.toExponential(3);
    return Number(val.toFixed(4)).toString();
  }

  function showError(message) {
    const banner = $("#error-banner");
    banner.textContent = message;
    banner.hidden = false;
  }

  function clearError() {
    const banner = $("#error-banner");
    banner.hidden = true;
    banner.textContent = "";
  }

  async function api(url, options = {}) {
    const response = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(payload.error || `Request failed (${response.status}).`);
    }
    return payload;
  }

  function switchPanel(panelId) {
    clearError();
    $$(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.panel === panelId);
    });
    $$(".panel").forEach((sec) => {
      sec.classList.toggle("active", sec.id === `panel-${panelId}`);
    });
    const meta = PAGE_META[panelId];
    if (meta) {
      $("#page-title").textContent = meta.title;
      $("#page-subtitle").textContent = meta.subtitle;
      $("#formula-chip").textContent = meta.formula;
    }
    if (panelId === "components") {
      loadComponents($("#component-search").value);
    } else if (panelId === "history") {
      loadHistory();
    }
  }

  function renderHeroAndSteps(container, { label, value, tiles = [], formula, substitution }) {
    const tilesHtml = tiles.length
      ? `<div class="metric-grid">${tiles
          .map(
            (t) =>
              `<div class="metric-tile"><div class="k">${escapeHtml(t.k)}</div><div class="v">${escapeHtml(t.v)}</div></div>`
          )
          .join("")}</div>`
      : "";

    container.innerHTML = `
      <div class="metric-hero">
        <div class="label">${escapeHtml(label)}</div>
        <div class="value">${escapeHtml(value)}</div>
      </div>
      ${tilesHtml}
      <div class="steps-box">
        <div class="step-label">Formula &amp; Substitution</div>
        <div>${escapeHtml(formula)}</div>
        <div>${escapeHtml(substitution)}</div>
      </div>
    `;
  }

  /* Theme */
  function initTheme() {
    const saved = localStorage.getItem("toolkit-theme") || "dark";
    document.documentElement.setAttribute("data-theme", saved);
    $("#theme-label").textContent = saved === "dark" ? "Light mode" : "Dark mode";
    $("#theme-toggle").addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("toolkit-theme", next);
      $("#theme-label").textContent = next === "dark" ? "Light mode" : "Dark mode";
    });
  }

  /* 01 Ohm's Law */
  function updateOhmsFields() {
    $("#field-ohms-voltage").hidden = state.ohmsMode === "voltage";
    $("#field-ohms-current").hidden = state.ohmsMode === "current";
    $("#field-ohms-resistance").hidden = state.ohmsMode === "resistance";
  }

  function initOhmsLaw() {
    $$("[data-ohms-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.ohmsMode = btn.dataset.ohmsMode;
        $$("[data-ohms-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        updateOhmsFields();
        clearError();
      });
    });

    $('[data-preset="ohms"]').addEventListener("click", () => {
      state.ohmsMode = "current";
      $$("[data-ohms-mode]").forEach((b) => b.classList.toggle("active", b.dataset.ohmsMode === "current"));
      updateOhmsFields();
      $("#ohms-voltage").value = "12";
      $("#ohms-resistance").value = "6";
      $("#form-ohms-law").requestSubmit();
    });

    $("#form-ohms-law").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/ohms-law", {
          method: "POST",
          body: JSON.stringify({
            mode: state.ohmsMode,
            voltage: $("#ohms-voltage").value,
            current: $("#ohms-current").value,
            resistance: $("#ohms-resistance").value,
          }),
        });
        const card = $("#result-ohms-law");
        card.innerHTML = `<div class="card-header"><h2>Result</h2></div><div id="ohms-body"></div>`;
        renderHeroAndSteps($("#ohms-body"), {
          label: res.primary_label,
          value: res.primary_value,
          tiles: [
            { k: "Voltage (V)", v: `${formatCompact(res.voltage_v)} V` },
            { k: "Current (I)", v: `${formatCompact(res.current_a)} A` },
            { k: "Resistance (R)", v: `${formatCompact(res.resistance_ohm)} Ω` },
            { k: "Power (P = V×I)", v: `${formatCompact(res.power_w)} W` },
          ],
          formula: res.formula,
          substitution: res.substitution,
        });
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* 02 Resistors */
  function renderResistorDiagram() {
    const box = $("#resistor-diagram");
    const count = state.resistors.length;
    if (state.resistorMode === "series") {
      const shown = Math.min(count, 4);
      const spacing = 360 / (shown + 1);
      let body = `<line x1="16" y1="45" x2="344" y2="45" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />`;
      for (let i = 0; i < shown; i++) {
        const cx = spacing * (i + 1);
        body += `
          <rect x="${cx - 22}" y="31" width="44" height="28" rx="4" fill="var(--bg-elev)" stroke="var(--accent)" stroke-width="2" />
          <text x="${cx}" y="49" text-anchor="middle" fill="var(--text)" font-family="var(--mono)" font-size="11">R${i + 1}</text>
        `;
      }
      if (count > 4) {
        body += `<text x="330" y="24" text-anchor="end" fill="var(--muted)" font-size="10">+${count - 4} more</text>`;
      }
      box.innerHTML = `<svg viewBox="0 0 360 90" width="100%" height="90">${body}</svg>`;
    } else {
      const shown = Math.min(count, 3);
      const topY = 20;
      const stepY = shown === 1 ? 0 : 60 / (shown - 1);
      let branches = `<line x1="48" y1="${topY}" x2="48" y2="80" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />
                      <line x1="312" y1="${topY}" x2="312" y2="80" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />
                      <line x1="14" y1="50" x2="48" y2="50" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />
                      <line x1="312" y1="50" x2="346" y2="50" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />`;
      for (let i = 0; i < shown; i++) {
        const y = topY + stepY * i;
        branches += `
          <line x1="48" y1="${y}" x2="312" y2="${y}" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" />
          <rect x="148" y="${y - 11}" width="64" height="22" rx="4" fill="var(--bg-elev)" stroke="var(--accent)" stroke-width="2" />
          <text x="180" y="${y + 4}" text-anchor="middle" fill="var(--text)" font-family="var(--mono)" font-size="11">R${i + 1}</text>
        `;
      }
      if (count > 3) {
        branches += `<text x="344" y="14" text-anchor="end" fill="var(--muted)" font-size="10">+${count - 3} more</text>`;
      }
      box.innerHTML = `<svg viewBox="0 0 360 100" width="100%" height="100">${branches}</svg>`;
    }
  }

  function renderResistorInputs() {
    const container = $("#resistor-inputs");
    container.innerHTML = state.resistors
      .map(
        (val, idx) => `
          <div class="resistor-row">
            <span>R${idx + 1} (Ω)</span>
            <input type="number" step="any" min="0" data-r-index="${idx}" value="${escapeHtml(val)}" placeholder="Ohms" />
            <button type="button" class="icon-btn" data-remove-r="${idx}" title="Remove R${idx + 1}" ${state.resistors.length <= 2 ? "disabled" : ""}>×</button>
          </div>
        `
      )
      .join("");

    container.querySelectorAll("[data-r-index]").forEach((inp) => {
      inp.addEventListener("input", () => {
        state.resistors[Number(inp.dataset.rIndex)] = inp.value;
      });
    });

    container.querySelectorAll("[data-remove-r]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (state.resistors.length <= 2) return;
        state.resistors.splice(Number(btn.dataset.removeR), 1);
        renderResistorInputs();
        renderResistorDiagram();
      });
    });
    renderResistorDiagram();
  }

  function initResistors() {
    renderResistorInputs();
    $$("[data-resistor-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.resistorMode = btn.dataset.resistorMode;
        $$("[data-resistor-mode]").forEach((b) => b.classList.toggle("active", b === btn));
        renderResistorDiagram();
        clearError();
      });
    });

    $("#add-resistor-btn").addEventListener("click", () => {
      if (state.resistors.length >= 8) {
        showError("You can combine up to 8 resistors at a time.");
        return;
      }
      state.resistors.push(100);
      renderResistorInputs();
    });

    $("#form-resistors").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/resistors", {
          method: "POST",
          body: JSON.stringify({
            mode: state.resistorMode,
            resistors: state.resistors,
          }),
        });
        renderHeroAndSteps($("#result-resistors"), {
          label: res.primary_label,
          value: res.primary_value,
          tiles: [
            { k: "In Kilo-ohms", v: res.secondary_value },
            { k: "Resistor Count", v: String(res.resistors_ohm.length) },
            { k: "Connection", v: res.mode.toUpperCase() },
          ],
          formula: res.formula,
          substitution: res.substitution,
        });
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* 03 Signal Time Period */
  function initTimePeriod() {
    $$("[data-freq]").forEach((chip) => {
      chip.addEventListener("click", () => {
        $("#tp-frequency").value = chip.dataset.freq;
        $("#form-time-period").requestSubmit();
      });
    });

    $("#form-time-period").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/time-period", {
          method: "POST",
          body: JSON.stringify({ frequency_hz: $("#tp-frequency").value }),
        });
        const card = $("#result-time-period");
        card.innerHTML = `<div class="card-header"><h2>Result</h2></div><div id="tp-body"></div>`;
        renderHeroAndSteps($("#tp-body"), {
          label: res.primary_label,
          value: res.primary_value,
          tiles: [
            { k: "Milliseconds (ms)", v: `${formatCompact(res.period_ms)} ms` },
            { k: "Microseconds (µs)", v: `${formatCompact(res.period_us)} µs` },
            { k: "Nanoseconds (ns)", v: `${formatCompact(res.period_ns)} ns` },
          ],
          formula: res.formula,
          substitution: res.substitution,
        });
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* Waveform helper */
  function renderPwmSvg(container, dutyPct, avgLabel = null, highLabel = "HIGH", lowLabel = "0 V") {
    const d = Math.max(0, Math.min(100, Number(dutyPct) || 0));
    const xStart = 38;
    const width = 304;
    const cycles = 2;
    const cw = width / cycles;
    const yHigh = 24;
    const yLow = 96;

    let path = "";
    if (d === 0) {
      path = `M ${xStart} ${yLow} L ${xStart + width} ${yLow}`;
    } else if (d === 100) {
      path = `M ${xStart} ${yHigh} L ${xStart + width} ${yHigh}`;
    } else {
      const onW = (cw * d) / 100;
      const parts = [`M ${xStart} ${yLow}`];
      for (let c = 0; c < cycles; c++) {
        const x0 = xStart + c * cw;
        const xOff = x0 + onW;
        const xEnd = x0 + cw;
        parts.push(`L ${x0} ${yHigh} L ${xOff} ${yHigh} L ${xOff} ${yLow} L ${xEnd} ${yLow}`);
      }
      path = parts.join(" ");
    }

    const avgY = yLow - ((yLow - yHigh) * d) / 100;
    const avgLine = avgLabel
      ? `<line x1="${xStart}" y1="${avgY}" x2="${xStart + width}" y2="${avgY}" stroke="#34d399" stroke-width="1.8" stroke-dasharray="6 4" />
         <text x="${xStart + width - 2}" y="${Math.max(14, avgY - 5)}" text-anchor="end" fill="#34d399" font-family="var(--mono)" font-size="10">${escapeHtml(avgLabel)}</text>`
      : "";

    container.innerHTML = `
      <svg viewBox="0 0 360 120" width="100%" height="120" aria-label="PWM waveform">
        <line x1="${xStart}" y1="${yHigh}" x2="${xStart + width}" y2="${yHigh}" stroke="currentColor" stroke-opacity="0.12" />
        <line x1="${xStart}" y1="${yLow}" x2="${xStart + width}" y2="${yLow}" stroke="currentColor" stroke-opacity="0.25" />
        <text x="${xStart - 6}" y="${yHigh + 4}" text-anchor="end" fill="var(--muted)" font-family="var(--mono)" font-size="9">${escapeHtml(highLabel)}</text>
        <text x="${xStart - 6}" y="${yLow + 4}" text-anchor="end" fill="var(--muted)" font-family="var(--mono)" font-size="9">${escapeHtml(lowLabel)}</text>
        <path d="${path}" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linejoin="round" />
        ${avgLine}
        <text x="${xStart + width / 2}" y="114" text-anchor="middle" fill="var(--muted)" font-family="var(--mono)" font-size="10">Duty Cycle: ${d.toFixed(1)}% (2 periods shown)</text>
      </svg>
    `;
  }

  /* 04 Duty Cycle */
  function initDutyCycle() {
    renderPwmSvg($("#dc-waveform"), 50);

    $("#form-duty-cycle").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/duty-cycle", {
          method: "POST",
          body: JSON.stringify({
            on_time: $("#dc-on-time").value,
            total_period: $("#dc-total-period").value,
          }),
        });
        renderPwmSvg($("#dc-waveform"), res.duty_cycle_pct);
        renderHeroAndSteps($("#result-duty-cycle"), {
          label: res.primary_label,
          value: res.primary_value,
          tiles: [
            { k: "ON Time", v: `${formatCompact(res.on_time_s)} s` },
            { k: "OFF Time", v: `${formatCompact(res.off_time_s)} s` },
            { k: "Frequency (1/T)", v: `${formatCompact(res.frequency_hz)} Hz` },
          ],
          formula: res.formula,
          substitution: res.substitution,
        });
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* 05 PWM Average Voltage */
  function updateLivePwmPreview() {
    const vs = Number($("#pwm-voltage").value) || 0;
    const d = Math.max(0, Math.min(100, Number($("#pwm-duty").value) || 0));
    const avg = vs * (d / 100);
    renderPwmSvg($("#pwm-waveform"), d, `V_avg = ${formatCompact(avg)} V`, `${formatCompact(vs)}V`, "0V");
  }

  function initPwm() {
    updateLivePwmPreview();

    $("#pwm-duty-slider").addEventListener("input", () => {
      $("#pwm-duty").value = $("#pwm-duty-slider").value;
      updateLivePwmPreview();
    });
    $("#pwm-duty").addEventListener("input", () => {
      const val = Number($("#pwm-duty").value);
      if (Number.isFinite(val)) {
        $("#pwm-duty-slider").value = String(Math.max(0, Math.min(100, val)));
      }
      updateLivePwmPreview();
    });
    $("#pwm-voltage").addEventListener("input", updateLivePwmPreview);

    $$("[data-pwm]").forEach((chip) => {
      chip.addEventListener("click", () => {
        const [vs, d] = chip.dataset.pwm.split(",");
        $("#pwm-voltage").value = vs;
        $("#pwm-duty").value = d;
        $("#pwm-duty-slider").value = d;
        updateLivePwmPreview();
        $("#form-pwm").requestSubmit();
      });
    });

    $("#form-pwm").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/pwm", {
          method: "POST",
          body: JSON.stringify({
            supply_voltage: $("#pwm-voltage").value,
            duty_cycle_pct: $("#pwm-duty").value,
          }),
        });
        renderPwmSvg(
          $("#pwm-waveform"),
          res.duty_cycle_pct,
          `V_avg = ${formatCompact(res.average_voltage_v)} V`,
          `${formatCompact(res.supply_voltage_v)}V`,
          "0V"
        );
        renderHeroAndSteps($("#result-pwm"), {
          label: res.primary_label,
          value: res.primary_value,
          tiles: [
            { k: "Supply (V_s)", v: `${formatCompact(res.supply_voltage_v)} V` },
            { k: "Duty Cycle", v: `${formatCompact(res.duty_cycle_pct)}%` },
            { k: "Range", v: `0 V → ${formatCompact(res.v_high_v)} V` },
          ],
          formula: res.formula,
          substitution: res.substitution,
        });
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* 06 Logic Gates */
  function evalGateLocal(gate, a, b) {
    if (gate === "NOT") return 1 - a;
    if (gate === "AND") return a & b;
    if (gate === "OR") return a | b;
    if (gate === "XOR") return a ^ b;
    if (gate === "NAND") return 1 - (a & b);
    if (gate === "NOR") return 1 - (a | b);
    if (gate === "XNOR") return 1 - (a ^ b);
    return 0;
  }

  function renderGateDiagram() {
    const { gate, bitA, bitB } = state;
    const isNot = gate === "NOT";
    const y = evalGateLocal(gate, bitA, bitB);
    const wire = (v) => (v === 1 ? "#22d3ee" : "#566785");

    const inputsSvg = isNot
      ? `<line x1="30" y1="50" x2="115" y2="50" stroke="${wire(bitA)}" stroke-width="3" />
         <text x="16" y="54" fill="${wire(bitA)}" font-family="var(--mono)" font-size="12" font-weight="700">A=${bitA}</text>`
      : `<line x1="30" y1="36" x2="115" y2="36" stroke="${wire(bitA)}" stroke-width="3" />
         <line x1="30" y1="64" x2="115" y2="64" stroke="${wire(bitB)}" stroke-width="3" />
         <text x="16" y="40" fill="${wire(bitA)}" font-family="var(--mono)" font-size="12" font-weight="700">A=${bitA}</text>
         <text x="16" y="68" fill="${wire(bitB)}" font-family="var(--mono)" font-size="12" font-weight="700">B=${bitB}</text>`;

    $("#gate-diagram").innerHTML = `
      <svg viewBox="0 0 320 100" width="100%" height="100" aria-label="${escapeHtml(gate)} gate diagram">
        ${inputsSvg}
        <rect x="115" y="20" width="90" height="60" rx="12" fill="var(--bg-elev)" stroke="var(--accent)" stroke-width="2.2" />
        <text x="160" y="55" text-anchor="middle" fill="var(--text)" font-family="var(--mono)" font-size="15" font-weight="700">${escapeHtml(gate)}</text>
        <line x1="205" y1="50" x2="262" y2="50" stroke="${wire(y)}" stroke-width="3" />
        <circle cx="268" cy="50" r="8" fill="${y ? "#34d399" : "var(--bg-elev)"}" stroke="${y ? "#34d399" : "#566785"}" stroke-width="2" />
        <text x="284" y="54" fill="${wire(y)}" font-family="var(--mono)" font-size="12" font-weight="700">Y=${y}</text>
      </svg>
    `;
  }

  function initLogicGates() {
    $$("[data-gate]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.gate = btn.dataset.gate;
        $$("[data-gate]").forEach((b) => b.classList.toggle("active", b === btn));
        $("#bit-card-b").hidden = state.gate === "NOT";
        renderGateDiagram();
        clearError();
      });
    });

    $$(".bit-toggle").forEach((group) => {
      const bit = group.dataset.bit;
      group.querySelectorAll(".bit-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const val = Number(btn.dataset.val);
          if (bit === "a") state.bitA = val;
          else state.bitB = val;
          group.querySelectorAll(".bit-btn").forEach((b) => b.classList.toggle("active", b === btn));
          renderGateDiagram();
        });
      });
    });

    renderGateDiagram();

    $("#form-logic-gates").addEventListener("submit", async (e) => {
      e.preventDefault();
      clearError();
      try {
        const res = await api("/api/logic-gate", {
          method: "POST",
          body: JSON.stringify({
            gate: state.gate,
            a: state.bitA,
            b: state.gate === "NOT" ? null : state.bitB,
          }),
        });

        const isNot = res.gate === "NOT";
        const rowsHtml = res.truth_table
          .map((row) => {
            const active = isNot
              ? row.a === res.a
              : row.a === res.a && row.b === res.b;
            return `<tr class="${active ? "active-row" : ""}">
              <td class="mono">${row.a}</td>
              ${isNot ? "" : `<td class="mono">${row.b}</td>`}
              <td class="mono">${row.y}</td>
            </tr>`;
          })
          .join("");

        $("#result-logic-gates").innerHTML = `
          <div class="metric-hero">
            <div class="label">${escapeHtml(res.primary_label)} · ${escapeHtml(res.formula)}</div>
            <div class="value">${escapeHtml(res.substitution)}</div>
          </div>
          <table class="data-table">
            <thead>
              <tr><th>A</th>${isNot ? "" : "<th>B</th>"}<th>Y</th></tr>
            </thead>
            <tbody>${rowsHtml}</tbody>
          </table>
        `;
        refreshHistoryBadge();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* 07 Component Dictionary */
  async function loadComponents(query = "") {
    try {
      const url = `/api/components?q=${encodeURIComponent(query)}`;
      const res = await api(url);
      const grid = $("#component-grid");
      if (!res.components.length) {
        grid.innerHTML = `<div class="result-placeholder">No matching components found for "${escapeHtml(query)}".</div>`;
        return;
      }
      grid.innerHTML = res.components
        .map(
          (c) => `
          <article class="component-card">
            <div class="component-card-top">
              <div class="component-name">${escapeHtml(c.name)}</div>
              <span class="component-cat">${escapeHtml(c.category)}</span>
            </div>
            <p class="component-desc">${escapeHtml(c.description)}</p>
            <div class="component-meta">
              <span>${escapeHtml(c.unit)}</span>
              <span>${escapeHtml(c.formula)}</span>
            </div>
          </article>
        `
        )
        .join("");
    } catch (err) {
      showError(err.message);
    }
  }

  function initComponents() {
    let timer = null;
    $("#component-search").addEventListener("input", (e) => {
      clearTimeout(timer);
      timer = setTimeout(() => loadComponents(e.target.value), 120);
    });
  }

  /* 08 History */
  async function refreshHistoryBadge() {
    try {
      const res = await api("/api/history");
      $("#history-count-badge").textContent = String(res.history.length);
      return res.history;
    } catch {
      return [];
    }
  }

  async function loadHistory() {
    try {
      const entries = await refreshHistoryBadge();
      const wrap = $("#history-container");
      if (!entries.length) {
        wrap.innerHTML = `<div class="result-placeholder">No saved calculations yet. Run any tool to record history automatically.</div>`;
        return;
      }
      wrap.innerHTML = `
        <table class="data-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Module</th>
              <th>Result Summary</th>
            </tr>
          </thead>
          <tbody>
            ${entries
              .map(
                (entry) => `
                <tr>
                  <td class="mono">${escapeHtml(entry.timestamp)}</td>
                  <td><span class="tool-pill">${escapeHtml(entry.tool)}</span></td>
                  <td class="mono">${escapeHtml(entry.summary)}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
    } catch (err) {
      showError(err.message);
    }
  }

  function initHistory() {
    $("#clear-history-btn").addEventListener("click", async () => {
      clearError();
      try {
        await api("/api/history", { method: "DELETE" });
        loadHistory();
      } catch (err) {
        showError(err.message);
      }
    });
  }

  /* Backend health check */
  async function checkHealth() {
    const pill = $("#backend-status");
    try {
      await api("/api/health");
      pill.classList.remove("offline");
      pill.querySelector("span:last-child").textContent = "Python API Connected";
    } catch {
      pill.classList.add("offline");
      pill.querySelector("span:last-child").textContent = "API Offline";
    }
  }

  /* Boot */
  $$(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchPanel(btn.dataset.panel));
  });

  initTheme();
  initOhmsLaw();
  initResistors();
  initTimePeriod();
  initDutyCycle();
  initPwm();
  initLogicGates();
  initComponents();
  initHistory();
  checkHealth();
  refreshHistoryBadge();
})();
