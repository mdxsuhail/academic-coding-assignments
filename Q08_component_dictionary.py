# Batch 9 - Program 8
# Store component names and basic functions in a dictionary.
# Allow the user to search for a component.

component_functions = {
    "resistor": "Limits or controls the flow of electric current.",
    "capacitor": "Stores electrical energy in an electric field.",
    "diode": "Allows current mainly in one direction.",
    "led": "Emits light when forward biased.",
    "logic gate": "Performs a Boolean operation on one or more binary inputs."
}

print("Available components:", ", ".join(component_functions.keys()))
search_name = input("Enter the component name to search: ").strip().lower()

if search_name in component_functions:
    print(search_name.title(), ":", component_functions[search_name])
else:
    print("Component not found. Check the spelling and try again.")

# Test cases:
# 1) Input: resistor -> Displays resistor function
# 2) Input: LED -> Displays LED function
# 3) Input: transistor -> Component not found
