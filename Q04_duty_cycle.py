# Batch 9 - Program 4
# Calculate duty cycle from ON time and total period.

try:
    on_time = float(input("Enter ON time (seconds): "))
    total_period = float(input("Enter total time period (seconds): "))

    if on_time < 0 or total_period <= 0:
        print("Invalid input: ON time cannot be negative and period must be positive.")
    elif on_time > total_period:
        print("Invalid input: ON time cannot be greater than total period.")
    else:
        duty_cycle = (on_time / total_period) * 100
        print(f"Duty cycle = {duty_cycle:.2f}%")

except ValueError:
    print("Invalid input. Enter numeric values.")

# Formula: Duty cycle (%) = (ON time / Total period) * 100
# Test cases:
# 1) ON=0.005, period=0.010 -> 50%
# 2) ON=0.010, period=0.010 -> 100% (boundary)
# 3) ON=0.012, period=0.010 -> Invalid
