'''
Q. Write a program to apply various code optimization
techniques for given three address code.
'''

import re

# ---------------- INPUT TAC ---------------- #

print("Enter Three Address Code")
print("Type END to stop\n")

tac = []

while True:

    line = input()

    if line.upper() == "END":
        break

    tac.append(line)

# ---------------- OPTIMIZATION ---------------- #

optimized = []

# Store computed expressions
expr_table = {}

# Store constants
constants = {}

print("\n===== OPTIMIZED CODE =====\n")

for line in tac:

    line = line.strip()

    # Match TAC format
    # Example: t1 = a + b

    match = re.match(r'(\w+)\s*=\s*(.+)', line)

    if not match:
        optimized.append(line)
        continue

    left = match.group(1)
    right = match.group(2)

    # -------------------------------------------------
    # 1. CONSTANT PROPAGATION
    # -------------------------------------------------

    for var in constants:

        right = re.sub(rf'\b{var}\b', str(constants[var]), right)

    # -------------------------------------------------
    # 2. CONSTANT FOLDING
    # -------------------------------------------------

    try:

        value = eval(right)

        print(f"{left} = {value}")

        constants[left] = value

        optimized.append(f"{left} = {value}")

        continue

    except:
        pass

    # -------------------------------------------------
    # 3. ALGEBRAIC SIMPLIFICATION
    # -------------------------------------------------

    # x + 0
    right = right.replace("+ 0", "")
    right = right.replace("0 +", "")

    # x * 1
    right = right.replace("* 1", "")
    right = right.replace("1 *", "")

    # x * 0
    if "* 0" in right or "0 *" in right:
        right = "0"

    # -------------------------------------------------
    # 4. COMMON SUBEXPRESSION ELIMINATION
    # -------------------------------------------------

    if right in expr_table:

        prev = expr_table[right]

        print(f"{left} = {prev}")

        optimized.append(f"{left} = {prev}")

    else:

        expr_table[right] = left

        print(f"{left} = {right}")

        optimized.append(f"{left} = {right}")

# ---------------- FINAL OUTPUT ---------------- #

print("\n===== FINAL OPTIMIZED TAC =====\n")

for line in optimized:
    print(line)