BATCH 9 - PYTHON PROGRAMMING ASSIGNMENT
ECE 3rd Semester

ramming AssigThis folder contains ten separate Python programs matching the ten Batch 9
Assignment 1 questions in the ECE Python Prognment Handbook.

HOW TO RUN
1. Extract this ZIP file.
2. Open the folder in Python IDLE or VS Code.
3. Run each Qxx_*.py file separately.
4. For Program 9, keep measurements.txt in the same folder as
   Q09_voltage_file_check.py. The program creates voltage_report.txt.
5. Program 10 is the menu-driven toolkit. It saves calculations in
   calculation_history.txt when the user chooses Save or Exit.

FORMULAS AND ASSUMPTIONS
Q2: kilo-ohms = ohms / 1000
Q3: T = 1 / f
Q4: Duty cycle (%) = (ON time / total period) * 100
Q5: Ideal PWM average voltage = supply voltage * duty-cycle fraction.
    Assumption: ideal PWM switches between 0 V and the supply voltage.
Q6: NOT output = 1 - input
Q7: XOR output = A ^ B (1 when inputs differ).
Q9: Measurements are simulated voltage readings in volts; the user defines
    the acceptable inclusive range.
Q10: Series resistance = R1 + R2
     Parallel resistance = (R1 * R2) / (R1 + R2)
     Ohm's law: V = I * R

TESTING
Each program includes sample test cases in its comments. Test normal,
boundary and invalid inputs as shown. Programs 1-8 are short standalone
exercises; Program 9 demonstrates file reading and report writing; Program
10 combines the specified toolkit features using functions, a dictionary,
a list for history, validation and exception handling.

IMPORTANT
These are educational calculations/simulations. They do not replace
laboratory measurements or safety-certified circuit design.
