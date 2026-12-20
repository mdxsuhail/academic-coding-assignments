# Batch 9 — Basic Electronics & Digital Logic Toolkit

A complete **full-stack (Web UI + Python backend)** menu-driven electronics toolkit with zero external dependencies (uses only Python's standard library).

## Features

- **01 Ohm's Law**: Solve for Current (`I`), Voltage (`V`), or Resistance (`R`), plus Power (`P = V × I`).
- **02 Resistor Combinations**: Series and parallel equivalent resistance for **2 or more resistors**, with a live SVG circuit sketch.
- **03 Signal Time Period**: `T = 1 / f` displayed in `s`, `ms`, `µs`, and `ns`.
- **04 Duty Cycle**: Computes duty cycle %, OFF time, and frequency with a live SVG square-wave preview.
- **05 PWM Average Voltage**: Ideal PWM output `V_avg = V_s × (D / 100)` with an interactive slider and dashed `V_avg` waveform indicator.
- **06 Digital Logic Gates**: Supports `NOT`, `AND`, `OR`, `XOR`, `NAND`, `NOR`, and `XNOR` with live signal wires and highlighted truth tables.
- **07 Component Dictionary**: Searchable Python dictionary of common electronics components (`Resistor`, `Capacitor`, `Inductor`, `Diode`, `LED`, `Transistor`, `Logic Gate`, `PWM Signal`).
- **08 Calculation History**: Automatically persists every calculation to both `history/calculation_history.json` and `history/calculation_history.txt`, with one-click `.txt` export and Clear button.
- **Input Validation**: Rejects missing, non-numeric, negative, out-of-range, non-binary, and zero-division inputs on the Python backend.

## Folder Structure

```text
electronics_toolkit/
├── app.py                  # Python HTTP server & REST API (stdlib only)
├── backend.py              # Calculation engine, dictionary, validation, history & CLI menu
├── test_backend.py         # Automated unit + HTTP API integration tests
├── static/
│   ├── index.html          # Menu-driven web UI
│   ├── styles.css          # Responsive dark/light theme styling
│   └── app.js              # Frontend state, API calls & SVG visualizers
├── history/                # Created automatically on first calculation
│   ├── calculation_history.json
│   └── calculation_history.txt
└── README.md
```

## How to Run

### 1. Web UI + Python Backend (Recommended)

```powershell
cd electronics_toolkit
python app.py
```

Open **http://127.0.0.1:8000** in your browser.

*(Optional: set `TOOLKIT_PORT=9000` to use a different port.)*

### 2. Terminal Menu (CLI Mode)

```powershell
cd electronics_toolkit
python backend.py
```

### 3. Run Automated Tests

```powershell
cd electronics_toolkit
python -m unittest test_backend.py -v
```

## REST API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Backend status check |
| `GET` | `/api/components?q=...` | Search or list component dictionary |
| `POST` | `/api/ohms-law` | Calculate `current`, `voltage`, or `resistance` |
| `POST` | `/api/resistors` | Calculate `series` or `parallel` equivalent resistance |
| `POST` | `/api/time-period` | Calculate time period from `frequency_hz` |
| `POST` | `/api/duty-cycle` | Calculate duty cycle from `on_time` and `total_period` |
| `POST` | `/api/pwm` | Calculate ideal PWM average output voltage |
| `POST` | `/api/logic-gate` | Evaluate logic gate and return truth table |
| `GET` | `/api/history` | Retrieve saved history entries |
| `GET` | `/api/history/export` | Download `calculation_history.txt` |
| `DELETE` | `/api/history` | Clear saved history |
