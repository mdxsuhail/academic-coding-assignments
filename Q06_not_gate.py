# Batch 9 - Program 6
# Accept a binary input and display its NOT output.

binary_input = input("Enter a binary input (0 or 1): ").strip()

if binary_input == "0":
    print("NOT output = 1")
elif binary_input == "1":
    print("NOT output = 0")
else:
    print("Invalid input. Enter only 0 or 1.")

# NOT gate complements its input: 0 -> 1 and 1 -> 0.
# Test cases:
# 1) Input: 0 -> Output: 1
# 2) Input: 1 -> Output: 0
# 3) Input: 2 -> Invalid
