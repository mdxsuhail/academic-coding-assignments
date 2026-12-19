# Batch 9 - Program 10
# Menu-driven electronics toolkit:
# Ohm's law, resistor combinations, time period, duty cycle and logic gates.

def get_positive_number(prompt, allow_zero=False):
    """Read a number and validate whether it is positive (or non-negative)."""
    value = float(input(prompt))
    if allow_zero:
        if value < 0:
            raise ValueError("Value cannot be negative.")
    elif value <= 0:
        raise ValueError("Value must be greater than zero.")
    return value


def ohms_law():
    print("\\nOHM'S LAW: V = I * R")
    print("1. Calculate current")
    print("2. Calculate voltage")
    print("3. Calculate resistance")
    choice = input("Choose (1-3): ").strip()

    if choice == "1":
        voltage = get_positive_number("Voltage (V): ", allow_zero=True)
        resistance = get_positive_number("Resistance (ohms): ")
        result = voltage / resistance
        message = f"Current = {result:.4f} A"
    elif choice == "2":
        current = get_positive_number("Current (A): ", allow_zero=True)
        resistance = get_positive_number("Resistance (ohms): ")
        result = current * resistance
        message = f"Voltage = {result:.4f} V"
    elif choice == "3":
        voltage = get_positive_number("Voltage (V): ", allow_zero=True)
        current = get_positive_number("Current (A): ")
        result = voltage / current
        message = f"Resistance = {result:.4f} ohms"
    else:
        raise ValueError("Invalid Ohm's law menu choice.")

    print(message)
    return message


def resistor_combinations():
    print("\\nRESISTOR COMBINATIONS")
    print("1. Series (two resistors)")
    print("2. Parallel (two resistors)")
    choice = input("Choose (1-2): ").strip()
    r1 = get_positive_number("Enter R1 (ohms): ")
    r2 = get_positive_number("Enter R2 (ohms): ")

    if choice == "1":
        equivalent = r1 + r2
        message = f"Series equivalent resistance = {equivalent:.4f} ohms"
    elif choice == "2":
        equivalent = (r1 * r2) / (r1 + r2)
        message = f"Parallel equivalent resistance = {equivalent:.4f} ohms"
    else:
        raise ValueError("Invalid resistor-combination choice.")

    print(message)
    return message


def calculate_time_period():
    frequency = get_positive_number("Enter frequency (Hz): ")
    period = 1 / frequency
    message = f"Time period = {period:.6g} seconds"
    print(message)
    return message


def calculate_duty_cycle():
    on_time = get_positive_number("Enter ON time (seconds): ", allow_zero=True)
    total_period = get_positive_number("Enter total period (seconds): ")
    if on_time > total_period:
        raise ValueError("ON time cannot exceed total period.")
    duty = (on_time / total_period) * 100
    message = f"Duty cycle = {duty:.2f}%"
    print(message)
    return message


def logic_gates():
    print("\\nLOGIC GATES")
    print("1. NOT")
    print("2. AND")
    print("3. OR")
    print("4. XOR")
    choice = input("Choose gate (1-4): ").strip()

    if choice == "1":
        a = int(input("Enter A (0 or 1): "))
        if a not in (0, 1):
            raise ValueError("Binary inputs must be 0 or 1.")
        output = 1 - a
        message = f"NOT {a} = {output}"
    elif choice in ("2", "3", "4"):
        a = int(input("Enter A (0 or 1): "))
        b = int(input("Enter B (0 or 1): "))
        if a not in (0, 1) or b not in (0, 1):
            raise ValueError("Binary inputs must be 0 or 1.")
        if choice == "2":
            output = a & b
            gate = "AND"
        elif choice == "3":
            output = a | b
            gate = "OR"
        else:
            output = a ^ b
            gate = "XOR"
        message = f"{gate}({a}, {b}) = {output}"
    else:
        raise ValueError("Invalid logic-gate choice.")

    print(message)
    return message


def save_history(history, filename="calculation_history.txt"):
    with open(filename, "a") as history_file:
        for item in history:
            history_file.write(item + "\\n")


def main():
    # Dictionary of component descriptions required for the Batch 9 toolkit.
    components = {
        "Resistor": "Limits current; measured in ohms.",
        "Capacitor": "Stores charge; measured in farads.",
        "Diode": "Conducts mainly in one direction.",
        "LED": "A light-emitting diode.",
        "Logic gate": "Performs a Boolean operation."
    }

    history = []

    while True:
        print("\\n===== BATCH 9 ELECTRONICS TOOLKIT =====")
        print("1. Ohm's law")
        print("2. Resistor combinations")
        print("3. Signal time period")
        print("4. Duty cycle")
        print("5. Basic logic gates")
        print("6. Search component description")
        print("7. Save calculation history")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                history.append(ohms_law())
            elif choice == "2":
                history.append(resistor_combinations())
            elif choice == "3":
                history.append(calculate_time_period())
            elif choice == "4":
                history.append(calculate_duty_cycle())
            elif choice == "5":
                history.append(logic_gates())
            elif choice == "6":
                name = input("Enter component name: ").strip().lower()
                found = False
                for component, description in components.items():
                    if component.lower() == name:
                        print(component + ":", description)
                        found = True
                        break
                if not found:
                    print("Component not found.")
            elif choice == "7":
                save_history(history)
                print("History saved to calculation_history.txt.")
                history.clear()
            elif choice == "0":
                if history:
                    save_history(history)
                    print("Unsaved history was saved.")
                print("Exiting toolkit. Goodbye!")
                break
            else:
                print("Invalid menu choice. Select 0 to 7.")
        except ValueError as error:
            print("Input error:", error)
        except OSError as error:
            print("File error:", error)


if __name__ == "__main__":
    main()

# Test cases:
# 1) Ohm's law current: V=12 V, R=6 ohms -> I=2 A.
# 2) Series: R1=100 ohms, R2=220 ohms -> 320 ohms.
# 3) Parallel: R1=100 ohms, R2=100 ohms -> 50 ohms.
# 4) Frequency=50 Hz -> period=0.02 s.
# 5) ON=0.005 s, period=0.01 s -> duty=50%.
# 6) XOR A=1, B=0 -> output=1.
# 7) Frequency=0 or invalid menu choice -> handled without crashing.
