# Q. Generate Intermediate Code using Pass 1 of a Two-Pass Assembler.

MOT = {
    "START":  ("AD", 1), "END":    ("AD", 2),
    "ORIGIN": ("AD", 3), "LTORG":  ("AD", 4), "EQU": ("AD", 5),
    "DC":     ("DL", 1), "DS":     ("DL", 2),
    "LOAD":   ("IS", 1), "ADD":    ("IS", 2), "MULT": ("IS", 3),
    "STORE":  ("IS", 4), "SUB":    ("IS", 5),
}

SYMTAB = []
LITTAB = []
POOLTAB = [0]

def sym_idx(s):
    return next((i for i, x in enumerate(SYMTAB) if x["sym"] == s), -1)

def add_sym(s, addr=-1):
    i = sym_idx(s)
    if i == -1:
        SYMTAB.append({"sym": s, "addr": addr})
    elif addr != -1 and SYMTAB[i]["addr"] == -1:
        SYMTAB[i]["addr"] = addr

def add_lit(l):
    for i, x in enumerate(LITTAB):
        if x["lit"] == l and x["addr"] == -1:
            return i
    LITTAB.append({"lit": l, "addr": -1})
    return len(LITTAB) - 1

def assign_lit(LC, IC):
    new = False
    for i in range(POOLTAB[-1], len(LITTAB)):
        if LITTAB[i]["addr"] == -1:
            LITTAB[i]["addr"] = LC
            IC.append(f"{LC:03d}  (DL,01)  (C,{LITTAB[i]['lit'][2:-1]})")
            LC += 1
            new = True
    if new:
        POOLTAB.append(len(LITTAB))
    return LC

def parse_line(t):
    if len(t) == 1: return "-", t[0].upper(), "-"
    if len(t) == 2:
        return ("-", t[0].upper(), t[1]) if t[0].upper() in MOT \
               else ("-", t[0].upper(), t[1])
    return t[0], t[1].upper(), t[2]

def generate_ic(source_lines):
    LC = 0
    IC = []

    for raw in source_lines:
        line = raw.split(";")[0].strip()
        if not line:
            continue
        t = line.split()
        label, mnem, op = parse_line(t)

        if label != "-" and mnem != "EQU":
            add_sym(label, LC)

        if mnem == "START":
            LC = int(op)
            IC.append(f"     (AD,01)  (C,{LC})")

        elif mnem == "DC":
            IC.append(f"{LC:03d}  (DL,01)  (C,{op})")
            LC += 1

        elif mnem == "DS":
            IC.append(f"{LC:03d}  (DL,02)  (C,{op})")
            LC += int(op)

        elif mnem == "LTORG":
            IC.append(f"{LC:03d}  (AD,04)")
            LC = assign_lit(LC, IC)

        elif mnem == "EQU":
            IC.append(f"     (AD,05)  (S,{label})  (S,{op})")

        elif mnem == "ORIGIN":
            IC.append(f"{LC:03d}  (AD,03)  (S,{op})")

        elif mnem == "END":
            LC = assign_lit(LC, IC)
            IC.append(f"{LC:03d}  (AD,02)")
            break

        else:
            cls, opc = MOT[mnem]
            if op.startswith("='"):
                li = add_lit(op)
                IC.append(f"{LC:03d}  ({cls},{opc:02d})  (L,{li+1})")
            elif op == "-":
                IC.append(f"{LC:03d}  ({cls},{opc:02d})")
            else:
                add_sym(op, -1)
                IC.append(f"{LC:03d}  ({cls},{opc:02d})  (S,{op})")
            LC += 1

    return IC

def print_ic(IC):
    print("\nINTERMEDIATE CODE (PASS 1)")
    print(f"{'Address':<10} {'IC Line'}")
    print("-" * 40)
    for line in IC:
        print(line)


print("===== INTERMEDIATE CODE GENERATOR (PASS 1) =====\n")
print("Enter assembly code. Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

IC = generate_ic(source_lines)
print_ic(IC)
