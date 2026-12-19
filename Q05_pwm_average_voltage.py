# Batch 9 - Program 5
# Calculate average output voltage of an ideal PWM signal.
# Assumption: ideal PWM switches between 0 V and the supply voltage.

try:
    supply_voltage = float(input("Enter supply voltage in volts: "))
    duty_cycle = float(input("Enter duty cycle (%): "))

    if supply_voltage < 0:
        print("Invalid input: supply voltage cannot be negative.")
    elif duty_cycle < 0 or duty_cycle > 100:
        print("Invalid input: duty cycle must be between 0 and 100%.")
    else:
        average_voltage = supply_voltage * (duty_cycle / 100)
        print(f"Average PWM output voltage = {average_voltage:.3f} V")

except ValueError:
    print("Invalid input. Enter numeric values.")

# Formula: Vavg = Vsupply * D, where D is duty cycle as a fraction.
# Test cases:
# 1) Vs=5 V, duty=50% -> 2.5 V
# 2) Vs=12 V, duty=0% -> 0 V (boundary)
# 3) Vs=5 V, duty=120% -> Invalid
