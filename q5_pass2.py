# Q. Generate Machine Code using Pass 2 of a Two-Pass Assembler.
#    (Runs Pass 1 internally first, then resolves IC into machine code.)

import re

MOT = {
    "START":  ("AD", 1), "END":    ("AD", 2),
    "ORIGIN": ("AD", 3), "LTORG":  ("AD", 4), "EQU": ("AD", 5),
    "DC":     ("DL", 1), "DS":     ("DL", 2),
    "LOAD":   ("IS", 1), "ADD":    ("IS", 2), "MULT": ("IS", 3),
    "STORE":  ("IS", 4), "SUB":    ("IS", 5),
}

SYMTAB  = []
LITTAB  = []
POOLTAB = [0]

def sym_idx(s):
    return next((i for i, x in enumerate(SYMTAB) if x["sym"] == s), -1)

def add_sym(s, addr=-1):
    i = sym_idx(s)
    if i == -1:
        SYMTAB.append({"sym": s, "addr": addr})
    elif addr != -1 and SYMTAB[i]["addr"] == -1:
        SYMTAB[i]["addr"] = addr

def sym_addr(s):
    i = sym_idx(s)
    return None if i == -1 or SYMTAB[i]["addr"] == -1 else SYMTAB[i]["addr"]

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
    if len(t) == 2: return "-", t[0].upper(), t[1]
    return t[0], t[1].upper(), t[2]

# ── Pass 1 (internal) ────────────────────────────────────
def pass1(source_lines):
    LC = 0
    IC = []
    for raw in source_lines:
        line = raw.split(";")[0].strip()
        if not line: continue
        t = line.split()
        label, mnem, op = parse_line(t)

        if label != "-" and mnem != "EQU":
            add_sym(label, LC)

        if mnem == "START":
            LC = int(op); IC.append(f"     (AD,01)  (C,{LC})")
        elif mnem == "DC":
            IC.append(f"{LC:03d}  (DL,01)  (C,{op})"); LC += 1
        elif mnem == "DS":
            IC.append(f"{LC:03d}  (DL,02)  (C,{op})"); LC += int(op)
        elif mnem == "LTORG":
            IC.append(f"{LC:03d}  (AD,04)"); LC = assign_lit(LC, IC)
        elif mnem == "EQU":
            IC.append(f"     (AD,05)  (S,{label})  (S,{op})")
        elif mnem == "END":
            LC = assign_lit(LC, IC); IC.append(f"{LC:03d}  (AD,02)"); break
        else:
            cls, opc = MOT.get(mnem, ("IS", 0))
            if op.startswith("='"):
                li = add_lit(op); IC.append(f"{LC:03d}  ({cls},{opc:02d})  (L,{li+1})")
            elif op == "-":
                IC.append(f"{LC:03d}  ({cls},{opc:02d})")
            else:
                add_sym(op, -1); IC.append(f"{LC:03d}  ({cls},{opc:02d})  (S,{op})")
            LC += 1
    return IC

# ── Pass 2 ───────────────────────────────────────────────
def pass2(IC):
    machine_code = []

    for line in IC:
        line = line.strip()
        if not line: continue

        addr_match = re.match(r'^(\d+)\s+', line)
        addr = int(addr_match.group(1)) if addr_match else None

        # skip assembler directives
        if "(AD," in line:
            continue

        # DC → store constant
        if "(DL,01)" in line:
            val = re.search(r'\(C,(\S+)\)', line).group(1)
            machine_code.append((addr, "+", val.zfill(6)))
            continue

        # DS → reserve words
        if "(DL,02)" in line:
            size = int(re.search(r'\(C,(\d+)\)', line).group(1))
            for off in range(size):
                machine_code.append((addr + off, "+", "000000"))
            continue

        # IS instruction
        is_match = re.search(r'\(IS,(\d+)\)', line)
        if is_match:
            opc = is_match.group(1)

            s_match = re.search(r'\(S,(\w+)\)', line)
            if s_match:
                resolved = sym_addr(s_match.group(1))
                machine_code.append((addr, opc, str(resolved).zfill(3)))
                continue

            l_match = re.search(r'\(L,(\d+)\)', line)
            if l_match:
                resolved = LITTAB[int(l_match.group(1)) - 1]["addr"]
                machine_code.append((addr, opc, str(resolved).zfill(3)))
                continue

            machine_code.append((addr, opc, "---"))

    return machine_code

def print_machine_code(mc):
    print("\nMACHINE CODE (PASS 2)")
    print(f"{'Address':<10} {'Opcode':<8} {'Operand'}")
    print("-" * 30)
    for addr, opc, operand in mc:
        print(f"{addr:<10} {opc:<8} {operand}")


print("===== MACHINE CODE GENERATOR (PASS 2) =====\n")
print("Enter assembly code. Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

IC = pass1(source_lines)
MC = pass2(IC)
print_machine_code(MC)







# START 100
# LOAD A
# ADD ='5'
# LTORG
# A DC 10
# B DS 2
# ADD ='3'
# STORE B
# END