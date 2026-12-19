# Batch 9 - Program 1
# Display a menu of basic electronic components.

print("===== BASIC ELECTRONIC COMPONENTS =====")
print("1. Resistor")
print("2. Capacitor")
print("3. Diode")
print("4. LED")
print("5. Logic Gate")

choice = input("Enter the component number (1-5): ").strip()

components = {
    "1": "Resistor",
    "2": "Capacitor",
    "3": "Diode",
    "4": "LED",
    "5": "Logic Gate"
}

if choice in components:
    print("Selected component:", components[choice])
else:
    print("Invalid choice. Please enter a number from 1 to 5.")

# Test cases:
# 1) Input: 1 -> Selected component: Resistor
# 2) Input: 5 -> Selected component: Logic Gate
# 3) Input: 8 -> Invalid choice
