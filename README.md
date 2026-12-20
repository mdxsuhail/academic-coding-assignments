# College Coding Assignments & Practice Solutions

A structured archive of my solutions to college computer science assignments, lab exercises, and problem-solving drills.

## 🎯 Purpose

- Maintain a clean, version-controlled record of my academic coursework.
- Practice writing readable, well-documented, and modular code.
- Analyze time and space complexity for algorithmic problems.

## 📂 Repository Structure

```text
academic-coding-assignments/
├── electronics_toolkit/
│   ├── app.py
│   ├── backend.py
│   ├── test_backend.py
│   ├── static/
│   │   ├── index.html
│   │   ├── styles.css
│   │   └── app.js
│   ├── history/
│   │   ├── calculation_history.json
│   │   └── calculation_history.txt
│   └── README.md
├── Q01_component_menu.py
├── Q02_resistor_value.py
├── Q03_signal_time_period.py
├── Q04_duty_cycle.py
├── Q05_pwm_average_voltage.py
├── Q06_not_gate.py
├── Q07_xor_truth_table.py
├── Q08_component_dictionary.py
├── Q09_voltage_file_check.py
├── Q10_menu_electronics_toolkit.py
├── measurements.txt
├── voltage_report.txt
├── README.txt
└── README.md
```

## 📋 Problem Index

| # | Problem Name | Topic | Language | Complexity |
| --- | --- | --- | --- | --- |
| 01 | [Basic Electronic Components Menu](Q01_component_menu.py) | Dictionaries / Menu Input | Python | O(1) Time / O(1) Space |
| 02 | [Resistor Value Converter (Ω to kΩ)](Q02_resistor_value.py) | Arithmetic / Input Validation | Python | O(1) Time / O(1) Space |
| 03 | [Signal Time Period Calculator](Q03_signal_time_period.py) | Arithmetic / Exception Handling | Python | O(1) Time / O(1) Space |
| 04 | [PWM Duty Cycle Calculator](Q04_duty_cycle.py) | Conditionals / Arithmetic | Python | O(1) Time / O(1) Space |
| 05 | [PWM Average Output Voltage](Q05_pwm_average_voltage.py) | Conditionals / Arithmetic | Python | O(1) Time / O(1) Space |
| 06 | [NOT Logic Gate](Q06_not_gate.py) | Logic Gates / Conditionals | Python | O(1) Time / O(1) Space |
| 07 | [XOR Gate Truth Table](Q07_xor_truth_table.py) | Nested Loops / Bitwise XOR | Python | O(1) Time / O(1) Space |
| 08 | [Component Description Dictionary](Q08_component_dictionary.py) | Dictionaries / String Handling | Python | O(1) Time / O(1) Space |
| 09 | [Voltage Measurement File Check](Q09_voltage_file_check.py) | File I/O / Exception Handling | Python | O(n) Time / O(n) Space |
| 10 | [Menu-Driven Electronics Toolkit](Q10_menu_electronics_toolkit.py) | Functions / Loops / Dict / List / File I/O | Python | O(1) per op / O(h) history space |

## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/mdxsuhail/academic-coding-assignments.git
   ```
2. Navigate to the folder and run any program with Python:
   ```bash
   cd academic-coding-assignments
   python Q01_component_menu.py
   ```
   - To launch the **Electronics Toolkit Web UI + Python Backend**, see [electronics_toolkit/README.md](electronics_toolkit/README.md):
     ```bash
     cd electronics_toolkit
     python app.py
     ```
     Then open `http://127.0.0.1:8000` (or run `python backend.py` for the terminal menu).
   - For **Program 9** (`Q09_voltage_file_check.py`), keep `measurements.txt` in the same folder; it generates `voltage_report.txt`.
   - For **Program 10** (`Q10_menu_electronics_toolkit.py`), calculations are saved to `calculation_history.txt` when you choose **Save** (`7`) or **Exit** (`0`).
