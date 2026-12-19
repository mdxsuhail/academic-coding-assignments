# Batch 9 - Program 9
# Read simulated voltage measurements from measurements.txt
# and identify values outside user-defined limits.
#
# Keep measurements.txt in the same folder as this Python file.
# One voltage measurement (in volts) should be written on each line.

def read_measurements(filename):
    measurements = []

    with open(filename, "r") as data_file:
        for line_number, line in enumerate(data_file, start=1):
            text = line.strip()

            if text == "":
                continue

            try:
                voltage = float(text)
                measurements.append((line_number, voltage))
            except ValueError:
                print(f"Skipping invalid entry on line {line_number}: {text}")

    return measurements


try:
    lower_limit = float(input("Enter lower voltage limit (V): "))
    upper_limit = float(input("Enter upper voltage limit (V): "))

    if lower_limit > upper_limit:
        print("Invalid limits: lower limit cannot exceed upper limit.")
    else:
        readings = read_measurements("measurements.txt")

        if not readings:
            print("No valid measurements were found.")
        else:
            print("\nVOLTAGE MEASUREMENT REPORT")
            print(f"Allowed range: {lower_limit} V to {upper_limit} V")
            print("Line  Voltage (V)  Status")
            print("---------------------------")

            outside_values = []
            for line_number, voltage in readings:
                if voltage < lower_limit or voltage > upper_limit:
                    status = "OUTSIDE LIMIT"
                    outside_values.append((line_number, voltage))
                else:
                    status = "Within limit"
                print(f"{line_number:<5} {voltage:<12g} {status}")

            print(f"\nTotal valid measurements: {len(readings)}")
            print(f"Measurements outside limits: {len(outside_values)}")

            with open("voltage_report.txt", "w") as report:
                report.write("VOLTAGE MEASUREMENT REPORT\n")
                report.write(f"Allowed range: {lower_limit} V to {upper_limit} V\n")
                for line_number, voltage in readings:
                    status = "OUTSIDE LIMIT" if (
                        voltage < lower_limit or voltage > upper_limit
                    ) else "Within limit"
                    report.write(
                        f"Line {line_number}: {voltage:g} V - {status}\n"
                    )
            print("Report saved to voltage_report.txt.")

except ValueError:
    print("Invalid input. Enter numeric voltage limits.")
except FileNotFoundError:
    print("File not found. Create measurements.txt in this program's folder.")
except OSError as error:
    print("File error:", error)

# Test cases:
# Use the supplied measurements.txt (2.5, 3.3, 5.2, 4.8, 0.5 V).
# 1) Limits 0 to 5 V -> 5.2 V is outside.
# 2) Limits 2.5 to 4.8 V -> 5.2 V and 0.5 V are outside.
# 3) Lower limit 5, upper limit 1 -> Invalid limits.
# 4) Missing measurements.txt -> File not found message.
