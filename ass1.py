'''
Q. Generate Symbol table, Literal table, Pool table & Intermediate code
   of a two-pass Assembler for the given source code.

PASS 1 : Builds SYMTAB, LITTAB, POOLTAB, Intermediate Code
PASS 2 : Reads Intermediate Code, resolves symbols/literals → Machine Code
'''

# ---------- MNEMONIC OPCODE TABLE ----------
MOT = {
    "START":  ("AD", 1), "END":    ("AD", 2),
    "ORIGIN": ("AD", 3), "LTORG":  ("AD", 4), "EQU": ("AD", 5),
    "DC":     ("DL", 1), "DS":     ("DL", 2),
    "LOAD":   ("IS", 1), "ADD":    ("IS", 2), "MULT": ("IS", 3),
    "STORE":  ("IS", 4), "SUB":    ("IS", 5),
}

SYMTAB   = []
LITTAB   = []
POOLTAB  = [0]
ERRORS   = []
WARNINGS = []


# =========================================================
# TABLE HELPERS
# =========================================================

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

def eval_expr(e):
    e = e.strip()
    if e.lstrip('-').isdigit():
        return int(e)
    if '+' in e:
        s, k = e.split('+', 1)
        b = sym_addr(s.strip())
        return None if b is None else b + int(k.strip())
    if '-' in e:
        s, k = e.split('-', 1)
        b = sym_addr(s.strip())
        return None if b is None else b - int(k.strip())
    return sym_addr(e)

def assign_lit(LC, IC):
    new_lits = False
    for i in range(POOLTAB[-1], len(LITTAB)):
        if LITTAB[i]["addr"] == -1:
            LITTAB[i]["addr"] = LC
            IC.append(f"{LC:03d}  (DL,01)  (C,{LITTAB[i]['lit'][2:-1]})")
            LC += 1
            new_lits = True
    if new_lits:
        POOLTAB.append(len(LITTAB))
    return LC


# =========================================================
# PARSE LINE  →  (label, mnemonic, operand)
# =========================================================

def parse_line(t):
    NO_OP_MNEMS = {"LTORG", "END"}
    if len(t) == 1:
        return "-", t[0].upper(), "-"
    if len(t) == 2:
        if t[0].upper() in MOT:
            return "-", t[0].upper(), t[1]
        elif t[1].upper() in NO_OP_MNEMS:
            return t[0], t[1].upper(), "-"
        else:
            return "-", t[0].upper(), t[1]
    return t[0], t[1].upper(), t[2]


# =========================================================
# PASS 1
# =========================================================

def pass1(source_lines):
    LC      = 0
    defined = set()
    used    = set()
    IC      = []

    for ln, raw in enumerate(source_lines, 1):
        line = raw.split(";")[0].strip()
        if not line:
            continue

        t = line.split()
        label, mnem, op = parse_line(t)

        # label processing
        if label != "-":
            if mnem != "EQU":
                if sym_idx(label) == -1:
                    add_sym(label, LC); defined.add(label)
                elif SYMTAB[sym_idx(label)]["addr"] != -1:
                    ERRORS.append(f"Line {ln}: Duplicate symbol '{label}'")
                else:
                    SYMTAB[sym_idx(label)]["addr"] = LC; defined.add(label)

        if mnem == "START":
            LC = int(op)
            IC.append(f"     (AD,01)  (C,{LC})")

        elif mnem == "DC":
            IC.append(f"{LC:03d}  (DL,01)  (C,{op})")
            LC += 1

        elif mnem == "DS":
            IC.append(f"{LC:03d}  (DL,02)  (C,{op})")
            LC += int(op)

        elif mnem == "ORIGIN":
            base = op.split('+')[0].split('-')[0].strip()
            if not base.isdigit():
                used.add(base)
            v = eval_expr(op)
            if v is None:
                ERRORS.append(f"Line {ln}: Undefined symbol in ORIGIN '{op}'")
            else:
                LC = v
            IC.append(f"{LC:03d}  (AD,03)  (S,{op})")

        elif mnem == "EQU":
            v = eval_expr(op)
            if v is None:
                ERRORS.append(f"Line {ln}: Undefined symbol in EQU '{op}'")
            else:
                add_sym(label, v); defined.add(label)
            IC.append(f"     (AD,05)  (S,{label})  (S,{op})")

        elif mnem == "LTORG":
            IC.append(f"{LC:03d}  (AD,04)")
            LC = assign_lit(LC, IC)

        elif mnem == "END":
            LC = assign_lit(LC, IC)
            IC.append(f"{LC:03d}  (AD,02)")
            break

        elif mnem not in MOT:
            ERRORS.append(f"Line {ln}: Invalid mnemonic '{mnem}'")

        else:
            cls, opc = MOT[mnem]
            if op.startswith("='"):
                li = add_lit(op)
                IC.append(f"{LC:03d}  ({cls},{opc:02d})  (L,{li + 1})")
            elif op == "-":
                IC.append(f"{LC:03d}  ({cls},{opc:02d})")
            else:
                used.add(op); add_sym(op, -1)
                IC.append(f"{LC:03d}  ({cls},{opc:02d})  (S,{op})")
            LC += 1

    for s in used:
        if s not in defined:
            ERRORS.append(f"Undefined symbol used: '{s}'")
    for s in defined:
        if s not in used:
            WARNINGS.append(f"Symbol declared but never used: '{s}'")

    return IC


# =========================================================
# PASS 2
# =========================================================

import re

def pass2(IC):
    '''
    Reads each line of Intermediate Code.
    Resolves:
        (S, NAME)  →  actual address from SYMTAB
        (L, N)     →  actual address from LITTAB[N-1]
    Generates final machine code.

    Machine code format:
        address  opcode  operand_address
    AD/DL directives are skipped (not real instructions).
    '''

    machine_code = []

    for line in IC:
        line = line.strip()
        if not line:
            continue

        # extract address prefix  e.g. "100"
        addr_match = re.match(r'^(\d+)\s+', line)
        addr = int(addr_match.group(1)) if addr_match else None

        # ── AD directives — skip (no machine code) ────────
        if "(AD," in line:
            continue

        # ── DL,01  →  DC  (store constant) ───────────────
        if "(DL,01)" in line:
            val_match = re.search(r'\(C,(\S+)\)', line)
            val = val_match.group(1) if val_match else "?"
            machine_code.append(f"{addr:03d}  +  {val.zfill(6)}")
            continue

        # ── DL,02  →  DS  (reserve space) ────────────────
        if "(DL,02)" in line:
            size_match = re.search(r'\(C,(\d+)\)', line)
            size = int(size_match.group(1)) if size_match else 1
            for offset in range(size):
                machine_code.append(f"{addr + offset:03d}  +  000000")
            continue

        # ── IS instruction ────────────────────────────────
        is_match = re.search(r'\(IS,(\d+)\)', line)
        if is_match:
            opc = is_match.group(1)          # e.g. "01"

            # resolve (S, NAME)
            s_match = re.search(r'\(S,(\w+)\)', line)
            if s_match:
                sym = s_match.group(1)
                resolved = sym_addr(sym)
                if resolved is None:
                    ERRORS.append(f"Pass2: Unresolved symbol '{sym}'")
                    resolved = "???"
                machine_code.append(f"{addr:03d}  {opc}  {str(resolved).zfill(3)}")
                continue

            # resolve (L, N)
            l_match = re.search(r'\(L,(\d+)\)', line)
            if l_match:
                lit_idx = int(l_match.group(1)) - 1
                resolved = LITTAB[lit_idx]["addr"]
                if resolved == -1:
                    ERRORS.append(f"Pass2: Unresolved literal L{lit_idx+1}")
                    resolved = "???"
                machine_code.append(f"{addr:03d}  {opc}  {str(resolved).zfill(3)}")
                continue

            # no operand
            machine_code.append(f"{addr:03d}  {opc}  ---")

    return machine_code


# =========================================================
# PRINT FUNCTIONS
# =========================================================

def print_mot():
    print("\nMNEMONIC OPCODE TABLE")
    print(f"{'Mnemonic':<10} {'Class':<6} {'Opcode'}")
    print("-" * 28)
    for m, (c, o) in MOT.items():
        print(f"{m:<10} {c:<6} {o:02d}")

def print_ic(IC):
    print("\nINTERMEDIATE CODE (PASS 1)")
    print("-" * 40)
    for line in IC:
        print(line)

def print_symtab():
    print("\nSYMBOL TABLE")
    print(f"{'Idx':<5} {'Symbol':<12} {'Address'}")
    print("-" * 25)
    for i, s in enumerate(SYMTAB, 1):
        print(f"{i:<5} {s['sym']:<12} {s['addr']}")

def print_littab():
    print("\nLITERAL TABLE")
    print(f"{'Idx':<5} {'Literal':<12} {'Address'}")
    print("-" * 25)
    for i, l in enumerate(LITTAB, 1):
        print(f"{i:<5} {l['lit']:<12} {l['addr']}")

def print_pooltab():
    print("\nPOOL TABLE")
    print(f"{'Pool':<6} {'Start Index'}")
    print("-" * 20)
    for i, p in enumerate(POOLTAB):
        print(f"{i:<6} {p}")

def print_machine_code(mc):
    print("\nMACHINE CODE (PASS 2)")
    print(f"{'Address':<10} {'Opcode':<8} {'Operand'}")
    print("-" * 30)
    for line in mc:
        parts = line.split()
        if len(parts) == 3:
            print(f"{parts[0]:<10} {parts[1]:<8} {parts[2]}")
        else:
            print(line)

def print_errors():
    print("\nERRORS")
    print("\n".join(ERRORS) if ERRORS else "No errors")

def print_warnings():
    print("\nWARNINGS")
    print("\n".join(WARNINGS) if WARNINGS else "No warnings")


# =========================================================
# MAIN
# =========================================================

print("\n===== TWO PASS ASSEMBLER =====\n")
print("Enter assembly source code.")
print("Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

# ── PASS 1 ───────────────────────────────────────────────
IC = pass1(source_lines)

print_mot()
print_ic(IC)
print_symtab()
print_littab()
print_pooltab()

# ── PASS 2 ───────────────────────────────────────────────
MC = pass2(IC)
print_machine_code(MC)

print_errors()
print_warnings()