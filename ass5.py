'''
Q. Write a program to generate Three Address Code (TAC)
for simple expressions, assignments, and if statements.

Example Inputs:

a = b + c * d

if (a+b)
x = y+z
'''

# ---------------- TAC GENERATOR ---------------- #

temp_count = 1


def new_temp():
    """Generate new temporary variable"""

    global temp_count

    temp = f"t{temp_count}"

    temp_count += 1

    return temp


# ---------------- EXPRESSION TAC ---------------- #

def generate_TAC(expr):

    expr = expr.replace(" ", "")

    # Remove outer parentheses
    if expr.startswith("(") and expr.endswith(")"):
        return generate_TAC(expr[1:-1])

    # ---------------- + and - ---------------- #

    paren = 0

    for i in range(len(expr)-1, -1, -1):

        if expr[i] == ')':
            paren += 1

        elif expr[i] == '(':
            paren -= 1

        elif paren == 0 and expr[i] in '+-':

            # Skip unary minus
            if i == 0:
                continue

            left = expr[:i]
            right = expr[i+1:]

            t1 = generate_TAC(left)
            t2 = generate_TAC(right)

            t = new_temp()

            print(f"{t} = {t1} {expr[i]} {t2}")

            return t

    # ---------------- POWER ** ---------------- #

    paren = 0

    for i in range(len(expr)-1, -1, -1):

        if expr[i] == ')':
            paren += 1

        elif expr[i] == '(':
            paren -= 1

        elif paren == 0 and expr[i:i+2] == '**':

            left = expr[:i]
            right = expr[i+2:]

            t1 = generate_TAC(left)
            t2 = generate_TAC(right)

            t = new_temp()

            print(f"{t} = {t1} ** {t2}")

            return t

    # ---------------- *, /, % ---------------- #

    paren = 0

    for i in range(len(expr)-1, -1, -1):

        if expr[i] == ')':
            paren += 1

        elif expr[i] == '(':
            paren -= 1

        elif paren == 0 and expr[i] in '*/%':

            left = expr[:i]
            right = expr[i+1:]

            t1 = generate_TAC(left)
            t2 = generate_TAC(right)

            t = new_temp()

            print(f"{t} = {t1} {expr[i]} {t2}")

            return t

    # ---------------- Unary Minus ---------------- #

    if expr.startswith('-'):

        val = generate_TAC(expr[1:])

        t = new_temp()

        print(f"{t} = -{val}")

        return t

    # ---------------- Base Case ---------------- #

    return expr


# ---------------- ASSIGNMENT ---------------- #

def handle_assignment(line):

    if '=' in line:

        left, right = line.split('=', 1)

        left = left.strip()
        right = right.strip()

        t = generate_TAC(right)

        print(f"{left} = {t}")


# ---------------- IF STATEMENT ---------------- #

def handle_if(line, stmt):

    cond = line[line.find("(")+1:line.find(")")]

    t_cond = generate_TAC(cond)

    print(f"if {t_cond} goto L1")
    print("goto L2")

    print("L1:")

    handle_assignment(stmt)

    print("L2:")


# ---------------- MAIN PROGRAM ---------------- #

print("Three Address Code Generator")
print("Type 'exit' to quit\n")

# while True:

#     line = input("Enter expression/assignment/if: ").strip()

#     if line.lower() == 'exit':
#         print("Exiting...")
#         break

#     print("\nThree Address Code:\n")

#     if line.startswith("if"):

#         stmt = input("Enter statement inside if: ").strip()

#         handle_if(line, stmt)

#     else:

#         handle_assignment(line)

#     print()


while True:

    line = input("Enter statement: ").strip()

    if line.lower() == "exit":
        break

    print("\nThree Address Code:\n")

    if line.startswith("if"):

        stmt = input("Enter statement inside if: ").strip()

        handle_if(line, stmt)

    else:

        handle_assignment(line)

    print()