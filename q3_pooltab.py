# Q. Generate Pool Table using Pass 1 of a Two-Pass Assembler.

LITTAB  = []
POOLTAB = [0]   # pool 0 starts at literal index 0

def add_lit(l):
    for i, x in enumerate(LITTAB):
        if x["lit"] == l and x["addr"] == -1:
            return
    LITTAB.append({"lit": l, "addr": -1})

def close_pool():
    """Close current pool and start a new one if new literals exist."""
    if len(LITTAB) > POOLTAB[-1]:
        POOLTAB.append(len(LITTAB))

def build_pooltab(source_lines):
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
        elif mnem == "LTORG":
            close_pool()    # LTORG closes current pool → starts new pool
        elif mnem == "END":
            close_pool()    # END closes final pool
            break
        elif mnem not in ("ORIGIN", "EQU"):
            if op.startswith("='"):
                add_lit(op)
            LC += 1

def print_pooltab():
    print("\nPOOL TABLE")
    print(f"{'Pool No':<10} {'Literal Start Index'}")
    print("-" * 30)
    for i, p in enumerate(POOLTAB):
        print(f"{i:<10} {p}")

    print("\nLITERAL TABLE (with pool info)")
    print(f"{'Idx':<6} {'Literal':<12} {'Pool No'}")
    print("-" * 28)
    for i, l in enumerate(LITTAB):
        pool_no = next(
            (p - 1 for p in range(len(POOLTAB) - 1, 0, -1)
             if i >= POOLTAB[p - 1]), 0
        )
        print(f"{i+1:<6} {l['lit']:<12} {pool_no}")


print("===== POOL TABLE GENERATOR =====\n")
print("Enter assembly code. Type END to stop.\n")

source_lines = []
while True:
    line = input()
    source_lines.append(line)
    if line.strip().upper() == "END":
        break

build_pooltab(source_lines)
print_pooltab()
