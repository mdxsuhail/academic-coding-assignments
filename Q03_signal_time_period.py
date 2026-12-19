# Batch 9 - Program 3
# Calculate the time period of a digital signal from its frequency.

try:
    frequency_hz = float(input("Enter signal frequency in hertz (Hz): "))

    if frequency_hz <= 0:
        print("Invalid input: frequency must be greater than zero.")
    else:
        time_period_seconds = 1 / frequency_hz
        print(f"Frequency = {frequency_hz:g} Hz")
        print(f"Time period = {time_period_seconds:g} seconds")
        print(f"Time period = {time_period_seconds * 1000:g} milliseconds")

except ValueError:
    print("Invalid input. Enter a numeric frequency.")

# Formula: T = 1 / f
# Test cases:
# 1) Input: 50 -> T = 0.02 s
# 2) Input: 1000 -> T = 0.001 s
# 3) Input: 0 -> Invalid; division by zero is prevented
