# Batch 9 - Program 2
# Accept a resistor value in ohms and display ohms and kilo-ohms.

try:
    resistance_ohms = float(input("Enter resistance in ohms: "))

    if resistance_ohms < 0:
        print("Invalid input: resistance cannot be negative.")
    else:
        resistance_kohms = resistance_ohms / 1000
        print(f"Resistance = {resistance_ohms:g} ohms")
        print(f"Resistance = {resistance_kohms:g} kilo-ohms")

except ValueError:
    print("Invalid input. Enter a numeric resistance value.")

# Formula: Resistance (kilo-ohms) = Resistance (ohms) / 1000
# Test cases:
# 1) Input: 4700 -> 4700 ohms, 4.7 kilo-ohms
# 2) Input: 0 -> 0 ohms, 0 kilo-ohms (boundary)
# 3) Input: -10 -> Invalid negative resistance
