# Batch 9 - Program 7
# Generate and display the truth table of an XOR gate.

print("XOR GATE TRUTH TABLE")
print("A  B  Y")
print("---------")

for A in (0, 1):
    for B in (0, 1):
        Y = A ^ B
        print(A, " ", B, " ", Y)

# XOR output is 1 when the two inputs are different.
# Test cases / expected rows:
# A=0, B=0 -> Y=0
# A=0, B=1 -> Y=1
# A=1, B=0 -> Y=1
# A=1, B=1 -> Y=0
