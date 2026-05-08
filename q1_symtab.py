# Q. Generate Symbol Table using Pass 1 of a Two-Pass Assembler.

import re

SYMTAB = []

def sym_idx(s):
    return next((i for i, x in enumerate(SYMTAB) if x["sym"] == s), -1)

def add_sym(s, addr=-1):
    i = sym_idx(s)
    if i == -1:
        SYMTAB.append({"sym": s, "addr": addr})
    elif addr != -1 and SYMTAB[i]["addr"] == -1:
        SYMTAB[i]["addr"] = addr

def build_symtab(source_lines):
    LC = 0
    for raw in source_lines:
        line = raw.split(";")[0].strip()
        if not line:
            continue
        t = line.split()

        # parse label, mnem, op
        if len(t) == 1:
            label, mnem, op = "-", t[0].upper(), "-"
        elif len(t) == 2:
            label, mnem, op = "-", t[0].upper(), t[1]
        else:
            label, mnem, op = t[0], t[1].upper(), t[2]

        # assign label to current LC
        if label != "-" and mnem != "EQU":
            add_sym(label, LC)

        if mnem == "START":
            LC = int(op)
        elif mnem == "DC":
            LC += 1
        elif mnem == "DS":
            LC += int(op)
        elif mnem == "EQU":
            # symbol gets value of operand symbol
            ref = sym_idx(op)
            val = SYMTAB[ref]["addr"] if ref != -1 else LC
            add_sym(label, val)
        elif mnem == "END":
            break
        elif mnem not in ("LTORG", "ORIGIN", "START"):
            # IS instruction — operand may be forward-ref symbol
            if op != "-" and not op.startswith("='"):
                add_sym(op)   # forward reference with addr=-1
            LC += 1

def print_symtab():
    print("\nSYMBOL TABLE")
    print(f"{'Idx':<6} {'Symbol':<12} {'Address'}")
    print("-" * 28)
    for i, s in enumerate(SYMTAB, 1):
        addr = s["addr"] if s["addr"] != -1 else "undefined"
        print(f"{i:<6} {s['sym']:<12} {addr}")


print("===== SYMBOL TABLE GENERATOR =====\n")
print("Enter assembly code. Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

build_symtab(source_lines)
print_symtab()
