"""Batch 9 - Basic Electronics and Digital Logic Toolkit (Backend Module).

Provides validated calculation functions, a component-description dictionary,
persistent calculation history (JSON + TXT), and an optional CLI menu.
"""

from __future__ import annotations

from datetime import datetime
import json
import math
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
HISTORY_DIR = BASE_DIR / "history"
HISTORY_JSON = HISTORY_DIR / "calculation_history.json"
HISTORY_TXT = HISTORY_DIR / "calculation_history.txt"

COMPONENTS: dict[str, dict[str, str]] = {
    "Resistor": {
        "category": "Passive",
        "symbol": "R",
        "unit": "Ohm (Ω)",
        "description": "Limits or controls the flow of electric current and drops voltage according to Ohm's law.",
        "formula": "V = I × R",
    },
    "Capacitor": {
        "category": "Passive",
        "symbol": "C",
        "unit": "Farad (F)",
        "description": "Stores electrical energy in an electric field; used for filtering, coupling, and timing.",
        "formula": "Q = C × V",
    },
    "Inductor": {
        "category": "Passive",
        "symbol": "L",
        "unit": "Henry (H)",
        "description": "Stores energy in a magnetic field and opposes rapid changes in electric current.",
        "formula": "V = L × (dI / dt)",
    },
    "Diode": {
        "category": "Semiconductor",
        "symbol": "D",
        "unit": "Forward drop (V)",
        "description": "Allows electric current to flow primarily in one direction (anode to cathode).",
        "formula": "Ideal: forward ≈ 0.7 V (Si)",
    },
    "LED": {
        "category": "Optoelectronic",
        "symbol": "LED",
        "unit": "Forward voltage (V) / mA",
        "description": "Light-emitting diode that emits visible or infrared light when forward biased.",
        "formula": "R_limit = (V_s − V_f) / I_f",
    },
    "Transistor": {
        "category": "Semiconductor",
        "symbol": "Q",
        "unit": "Gain (β / hFE)",
        "description": "Three-terminal semiconductor device used to amplify signals or act as an electronic switch.",
        "formula": "I_C = β × I_B (BJT active)",
    },
    "Logic Gate": {
        "category": "Digital",
        "symbol": "NOT / AND / OR / XOR",
        "unit": "Binary (0 / 1)",
        "description": "Fundamental building block of digital circuits that executes Boolean logic on binary inputs.",
        "formula": "Y = f(A, B)",
    },
    "PWM Signal": {
        "category": "Signal",
        "symbol": "PWM",
        "unit": "Duty Cycle (%)",
        "description": "Pulse-Width Modulated square wave whose average voltage varies linearly with ON-time fraction.",
        "formula": "V_avg = V_s × (T_on / T)",
    },
}

SUPPORTED_GATES = ("NOT", "AND", "OR", "XOR", "NAND", "NOR", "XNOR")


def _fmt(value: float, decimals: int = 4) -> str:
    """Format floating-point numbers cleanly without unnecessary trailing zeros."""
    if value == 0:
        return "0"
    abs_val = abs(value)
    if abs_val >= 1e6 or abs_val < 1e-4:
        return f"{value:.4e}"
    return f"{value:.{decimals}f}".rstrip("0").rstrip(".")


def validate_number(
    raw_value: Any,
    label: str,
    *,
    allow_zero: bool = False,
    allow_negative: bool = False,
    max_value: float | None = None,
) -> float:
    """Convert raw input to a validated finite float."""
    if raw_value is None or (isinstance(raw_value, str) and raw_value.strip() == ""):
        raise ValueError(f"{label} is required.")
    if isinstance(raw_value, bool):
        raise ValueError(f"{label} must be a valid number.")

    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a numeric value.") from exc

    if not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number.")
    if not allow_negative and value < 0:
        raise ValueError(f"{label} cannot be negative.")
    if not allow_zero and value == 0:
        raise ValueError(f"{label} must be greater than zero.")
    if max_value is not None and value > max_value:
        raise ValueError(f"{label} must not exceed {_fmt(max_value)}.")

    return value


def validate_binary(raw_value: Any, label: str) -> int:
    """Validate that a logic-gate input is strictly 0 or 1."""
    if isinstance(raw_value, bool):
        return int(raw_value)
    if raw_value is None or (isinstance(raw_value, str) and raw_value.strip() == ""):
        raise ValueError(f"{label} is required (enter 0 or 1).")

    text = str(raw_value).strip()
    if text not in ("0", "1"):
        raise ValueError(f"{label} must be binary (0 or 1).")
    return int(text)


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_history() -> list[dict[str, Any]]:
    """Load saved calculation history from JSON storage."""
    if not HISTORY_JSON.exists():
        return []
    try:
        data = json.loads(HISTORY_JSON.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _write_history_files(entries: list[dict[str, Any]]) -> None:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_JSON.write_text(json.dumps(entries, indent=2), encoding="utf-8")

    lines = ["BATCH 9 - ELECTRONICS TOOLKIT CALCULATION HISTORY", "=" * 52]
    for idx, entry in enumerate(entries, start=1):
        lines.append(
            f"{idx}. [{entry['timestamp']}] {entry['tool']}: {entry['summary']}"
        )
    if not entries:
        lines.append("(No saved calculations yet.)")
    HISTORY_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_history(
    tool: str,
    summary: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
    *,
    persist: bool = True,
) -> dict[str, Any]:
    """Create a history entry and optionally save it to disk."""
    entry = {
        "id": int(datetime.now().timestamp() * 1000),
        "timestamp": _now_iso(),
        "tool": tool,
        "summary": summary,
        "inputs": inputs,
        "outputs": outputs,
    }
    if persist:
        entries = load_history()
        entries.insert(0, entry)
        _write_history_files(entries[:200])
    return entry


def clear_history() -> None:
    """Clear all saved calculation history."""
    _write_history_files([])


def export_history_text() -> str:
    """Return formatted plain-text calculation history for download."""
    if not HISTORY_TXT.exists():
        _write_history_files(load_history())
    return HISTORY_TXT.read_text(encoding="utf-8")


def calculate_ohms_law(
    mode: str,
    voltage: Any = None,
    current: Any = None,
    resistance: Any = None,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Solve Ohm's law (V = I * R) for current, voltage, or resistance."""
    normalized_mode = str(mode or "").strip().lower()

    if normalized_mode == "current":
        v = validate_number(voltage, "Voltage (V)", allow_zero=True)
        r = validate_number(resistance, "Resistance (Ω)")
        i = v / r
        p = v * i
        summary = f"I = {_fmt(i)} A (V = {_fmt(v)} V, R = {_fmt(r)} Ω, P = {_fmt(p)} W)"
        result = {
            "mode": "current",
            "voltage_v": v,
            "current_a": i,
            "resistance_ohm": r,
            "power_w": p,
            "primary_label": "Current (I)",
            "primary_value": f"{_fmt(i)} A",
            "formula": "I = V / R",
            "substitution": f"I = {_fmt(v)} / {_fmt(r)} = {_fmt(i)} A",
            "summary": summary,
        }
    elif normalized_mode == "voltage":
        i = validate_number(current, "Current (A)", allow_zero=True)
        r = validate_number(resistance, "Resistance (Ω)")
        v = i * r
        p = v * i
        summary = f"V = {_fmt(v)} V (I = {_fmt(i)} A, R = {_fmt(r)} Ω, P = {_fmt(p)} W)"
        result = {
            "mode": "voltage",
            "voltage_v": v,
            "current_a": i,
            "resistance_ohm": r,
            "power_w": p,
            "primary_label": "Voltage (V)",
            "primary_value": f"{_fmt(v)} V",
            "formula": "V = I × R",
            "substitution": f"V = {_fmt(i)} × {_fmt(r)} = {_fmt(v)} V",
            "summary": summary,
        }
    elif normalized_mode == "resistance":
        v = validate_number(voltage, "Voltage (V)", allow_zero=True)
        i = validate_number(current, "Current (A)")
        r = v / i
        p = v * i
        summary = f"R = {_fmt(r)} Ω (V = {_fmt(v)} V, I = {_fmt(i)} A, P = {_fmt(p)} W)"
        result = {
            "mode": "resistance",
            "voltage_v": v,
            "current_a": i,
            "resistance_ohm": r,
            "power_w": p,
            "primary_label": "Resistance (R)",
            "primary_value": f"{_fmt(r)} Ω",
            "formula": "R = V / I",
            "substitution": f"R = {_fmt(v)} / {_fmt(i)} = {_fmt(r)} Ω",
            "summary": summary,
        }
    else:
        raise ValueError("Mode must be 'current', 'voltage', or 'resistance'.")

    entry = append_history(
        "Ohm's Law",
        summary,
        {"mode": normalized_mode, "voltage": voltage, "current": current, "resistance": resistance},
        dict(result),
        persist=save,
    )
    result["history_entry"] = entry
    return result


def calculate_resistor_combination(
    mode: str,
    resistors: Any,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Calculate equivalent resistance for 2 or more resistors in series or parallel."""
    normalized_mode = str(mode or "").strip().lower()
    if normalized_mode not in ("series", "parallel"):
        raise ValueError("Mode must be 'series' or 'parallel'.")
    if not isinstance(resistors, list) or len(resistors) < 2:
        raise ValueError("Provide at least two resistor values.")

    values = [
        validate_number(value, f"R{idx}", allow_zero=False)
        for idx, value in enumerate(resistors, start=1)
    ]

    if normalized_mode == "series":
        eq = sum(values)
        formula = "R_eq = R1 + R2 + ... + Rn"
        joined = " + ".join(_fmt(v) for v in values)
        substitution = f"R_eq = {joined} = {_fmt(eq)} Ω"
    else:
        reciprocal_sum = sum(1.0 / v for v in values)
        eq = 1.0 / reciprocal_sum
        formula = "1 / R_eq = 1/R1 + 1/R2 + ... + 1/Rn"
        terms = " + ".join(f"1/{_fmt(v)}" for v in values)
        substitution = f"R_eq = 1 / ({terms}) = {_fmt(eq)} Ω"

    labels = ", ".join(f"{_fmt(v)} Ω" for v in values)
    summary = f"{normalized_mode.title()} R_eq = {_fmt(eq)} Ω ({labels})"
    result = {
        "mode": normalized_mode,
        "resistors_ohm": values,
        "equivalent_ohm": eq,
        "equivalent_kohm": eq / 1000.0,
        "primary_label": f"{normalized_mode.title()} Equivalent Resistance",
        "primary_value": f"{_fmt(eq)} Ω",
        "secondary_value": f"{_fmt(eq / 1000.0)} kΩ",
        "formula": formula,
        "substitution": substitution,
        "summary": summary,
    }
    entry = append_history(
        "Resistor Combination",
        summary,
        {"mode": normalized_mode, "resistors": values},
        dict(result),
        persist=save,
    )
    result["history_entry"] = entry
    return result


def calculate_time_period(
    frequency_hz: Any,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Calculate signal time period T = 1 / f in s, ms, µs, and ns."""
    f = validate_number(frequency_hz, "Frequency (Hz)")
    t_s = 1.0 / f
    t_ms = t_s * 1e3
    t_us = t_s * 1e6
    t_ns = t_s * 1e9

    summary = f"T = {_fmt(t_s, 6)} s ({_fmt(t_ms, 4)} ms) for f = {_fmt(f)} Hz"
    result = {
        "frequency_hz": f,
        "period_s": t_s,
        "period_ms": t_ms,
        "period_us": t_us,
        "period_ns": t_ns,
        "primary_label": "Time Period (T)",
        "primary_value": f"{_fmt(t_s, 6)} s",
        "formula": "T = 1 / f",
        "substitution": f"T = 1 / {_fmt(f)} = {_fmt(t_s, 6)} s",
        "summary": summary,
    }
    entry = append_history(
        "Signal Time Period",
        summary,
        {"frequency_hz": f},
        dict(result),
        persist=save,
    )
    result["history_entry"] = entry
    return result


def calculate_duty_cycle(
    on_time: Any,
    total_period: Any,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Calculate PWM duty cycle percentage from ON time and total period."""
    t_on = validate_number(on_time, "ON time (s)", allow_zero=True)
    t_total = validate_number(total_period, "Total period (s)")

    if t_on > t_total:
        raise ValueError("ON time cannot exceed total period.")

    duty_pct = (t_on / t_total) * 100.0
    t_off = t_total - t_on
    freq = 1.0 / t_total

    summary = f"Duty Cycle = {_fmt(duty_pct, 2)}% (T_on = {_fmt(t_on, 6)} s, T = {_fmt(t_total, 6)} s)"
    result = {
        "on_time_s": t_on,
        "off_time_s": t_off,
        "total_period_s": t_total,
        "frequency_hz": freq,
        "duty_cycle_pct": duty_pct,
        "primary_label": "Duty Cycle (D)",
        "primary_value": f"{_fmt(duty_pct, 2)}%",
        "formula": "D (%) = (T_on / T) × 100",
        "substitution": f"D = ({_fmt(t_on, 6)} / {_fmt(t_total, 6)}) × 100 = {_fmt(duty_pct, 2)}%",
        "summary": summary,
    }
    entry = append_history(
        "Duty Cycle",
        summary,
        {"on_time": t_on, "total_period": t_total},
        dict(result),
        persist=save,
    )
    result["history_entry"] = entry
    return result


def calculate_pwm_average_voltage(
    supply_voltage: Any,
    duty_cycle_pct: Any,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Calculate average output voltage of an ideal PWM signal (0 V to Vs)."""
    vs = validate_number(supply_voltage, "Supply voltage (V)", allow_zero=True)
    duty = validate_number(duty_cycle_pct, "Duty cycle (%)", allow_zero=True, max_value=100.0)
    v_avg = vs * (duty / 100.0)

    summary = f"V_avg = {_fmt(v_avg, 4)} V (V_s = {_fmt(vs)} V, D = {_fmt(duty, 2)}%)"
    result = {
        "supply_voltage_v": vs,
        "duty_cycle_pct": duty,
        "average_voltage_v": v_avg,
        "v_high_v": vs,
        "v_low_v": 0.0,
        "primary_label": "Average PWM Voltage (V_avg)",
        "primary_value": f"{_fmt(v_avg, 4)} V",
        "formula": "V_avg = V_s × (D / 100)",
        "substitution": f"V_avg = {_fmt(vs)} × ({_fmt(duty, 2)} / 100) = {_fmt(v_avg, 4)} V",
        "summary": summary,
    }
    entry = append_history(
        "PWM Average Voltage",
        summary,
        {"supply_voltage": vs, "duty_cycle_pct": duty},
        dict(result),
        persist=save,
    )
    result["history_entry"] = entry
    return result


def _eval_gate(gate: str, a: int, b: int | None = None) -> int:
    if gate == "NOT":
        return 1 - a
    assert b is not None
    if gate == "AND":
        return a & b
    if gate == "OR":
        return a | b
    if gate == "XOR":
        return a ^ b
    if gate == "NAND":
        return 1 - (a & b)
    if gate == "NOR":
        return 1 - (a | b)
    if gate == "XNOR":
        return 1 - (a ^ b)
    raise ValueError(f"Unsupported gate '{gate}'.")


def get_truth_table(gate: str) -> list[dict[str, int]]:
    """Generate the complete truth table for the given logic gate."""
    if gate == "NOT":
        return [{"a": a, "y": _eval_gate("NOT", a)} for a in (0, 1)]
    return [
        {"a": a, "b": b, "y": _eval_gate(gate, a, b)}
        for a in (0, 1)
        for b in (0, 1)
    ]


def calculate_logic_gate(
    gate: str,
    input_a: Any,
    input_b: Any = None,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Evaluate a supported digital logic gate and return its full truth table."""
    normalized_gate = str(gate or "").strip().upper()
    if normalized_gate not in SUPPORTED_GATES:
        raise ValueError(
            f"Unsupported gate '{gate}'. Choose one of: {', '.join(SUPPORTED_GATES)}."
        )

    a = validate_binary(input_a, "Input A")
    if normalized_gate == "NOT":
        b = None
        output = _eval_gate(normalized_gate, a)
        expr = f"NOT({a}) = {output}"
        formula = "Y = A'"
    else:
        b = validate_binary(input_b, "Input B")
        output = _eval_gate(normalized_gate, a, b)
        expr = f"{normalized_gate}({a}, {b}) = {output}"
        formulas = {
            "AND": "Y = A · B",
            "OR": "Y = A + B",
            "XOR": "Y = A ⊕ B",
            "NAND": "Y = (A · B)'",
            "NOR": "Y = (A + B)'",
            "XNOR": "Y = (A ⊕ B)'",
        }
        formula = formulas[normalized_gate]

    result = {
        "gate": normalized_gate,
        "a": a,
        "b": b,
        "output": output,
        "primary_label": f"{normalized_gate} Output (Y)",
        "primary_value": str(output),
        "formula": formula,
        "substitution": expr,
        "truth_table": get_truth_table(normalized_gate),
        "summary": expr,
    }
    entry = append_history(
        "Logic Gate",
        expr,
        {"gate": normalized_gate, "a": a, "b": b},
        {"output": output},
        persist=save,
    )
    result["history_entry"] = entry
    return result


def search_components(query: str = "") -> list[dict[str, str]]:
    """Search component dictionary by name, category, or description."""
    q = str(query or "").strip().lower()
    results = []
    for name, info in COMPONENTS.items():
        haystack = f"{name} {info['category']} {info['description']} {info['formula']}".lower()
        if not q or q in haystack:
            results.append({"name": name, **info})
    return results


def cli_menu() -> None:
    """Optional terminal menu interface using the same backend functions."""
    while True:
        print("\n===== BATCH 9 ELECTRONICS & DIGITAL LOGIC TOOLKIT =====")
        print("1. Ohm's Law")
        print("2. Resistor Combinations")
        print("3. Signal Time Period")
        print("4. Duty Cycle")
        print("5. PWM Average Output Voltage")
        print("6. Digital Logic Gates")
        print("7. Search Component Dictionary")
        print("8. View Saved History")
        print("9. Clear Saved History")
        print("0. Exit")
        choice = input("Select an option (0-9): ").strip()

        try:
            if choice == "1":
                mode = input("Solve for (current / voltage / resistance): ").strip().lower()
                if mode == "current":
                    res = calculate_ohms_law(mode, voltage=input("Voltage (V): "), resistance=input("Resistance (Ω): "))
                elif mode == "voltage":
                    res = calculate_ohms_law(mode, current=input("Current (A): "), resistance=input("Resistance (Ω): "))
                elif mode == "resistance":
                    res = calculate_ohms_law(mode, voltage=input("Voltage (V): "), current=input("Current (A): "))
                else:
                    raise ValueError("Enter current, voltage, or resistance.")
                print("Result:", res["summary"])
            elif choice == "2":
                mode = input("Connection (series / parallel): ").strip().lower()
                raw = input("Enter resistor values in ohms separated by commas (e.g. 100, 220): ")
                values = [item.strip() for item in raw.split(",") if item.strip()]
                res = calculate_resistor_combination(mode, values)
                print("Result:", res["summary"])
            elif choice == "3":
                res = calculate_time_period(input("Frequency (Hz): "))
                print("Result:", res["summary"])
            elif choice == "4":
                res = calculate_duty_cycle(input("ON time (s): "), input("Total period (s): "))
                print("Result:", res["summary"])
            elif choice == "5":
                res = calculate_pwm_average_voltage(input("Supply voltage (V): "), input("Duty cycle (%): "))
                print("Result:", res["summary"])
            elif choice == "6":
                gate = input(f"Gate ({', '.join(SUPPORTED_GATES)}): ").strip().upper()
                a = input("Input A (0 or 1): ")
                b = None if gate == "NOT" else input("Input B (0 or 1): ")
                res = calculate_logic_gate(gate, a, b)
                print("Result:", res["summary"])
            elif choice == "7":
                matches = search_components(input("Search keyword (blank for all): "))
                if not matches:
                    print("No matching components found.")
                for item in matches:
                    print(f"- {item['name']} ({item['category']}, {item['unit']}): {item['description']}")
            elif choice == "8":
                entries = load_history()
                if not entries:
                    print("No saved history yet.")
                for idx, entry in enumerate(entries, start=1):
                    print(f"{idx}. [{entry['timestamp']}] {entry['tool']}: {entry['summary']}")
            elif choice == "9":
                clear_history()
                print("History cleared.")
            elif choice == "0":
                print("Exiting toolkit. Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 0 to 9.")
        except ValueError as err:
            print("Input error:", err)


if __name__ == "__main__":
    cli_menu()
