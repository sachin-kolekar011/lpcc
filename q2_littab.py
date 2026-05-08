# Q. Generate Literal Table using Pass 1 of a Two-Pass Assembler.

LITTAB = []

def add_lit(l):
    for i, x in enumerate(LITTAB):
        if x["lit"] == l and x["addr"] == -1:
            return i
    LITTAB.append({"lit": l, "addr": -1})
    return len(LITTAB) - 1

def assign_lits(LC):
    """Assign addresses to all unresolved literals from current pool start."""
    for i in range(len(LITTAB)):
        if LITTAB[i]["addr"] == -1:
            LITTAB[i]["addr"] = LC
            LC += 1
    return LC

def build_littab(source_lines):
    LC = 0
    for raw in source_lines:
        line = raw.split(";")[0].strip()
        if not line:
            continue
        t = line.split()

        if len(t) == 1:
            mnem, op = t[0].upper(), "-"
        elif len(t) == 2:
            mnem, op = t[0].upper(), t[1]
        else:
            mnem, op = t[1].upper(), t[2]

        if mnem == "START":
            LC = int(op)
        elif mnem == "DC":
            LC += 1
        elif mnem == "DS":
            LC += int(op)
        elif mnem in ("LTORG", "END"):
            LC = assign_lits(LC)
            if mnem == "END":
                break
        elif mnem not in ("START", "ORIGIN", "EQU"):
            if op.startswith("='"):
                add_lit(op)
            LC += 1

def print_littab():
    print("\nLITERAL TABLE")
    print(f"{'Idx':<6} {'Literal':<12} {'Address'}")
    print("-" * 28)
    for i, l in enumerate(LITTAB, 1):
        print(f"{i:<6} {l['lit']:<12} {l['addr']}")


print("===== LITERAL TABLE GENERATOR =====\n")
print("Enter assembly code. Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

build_littab(source_lines)
print_littab()
