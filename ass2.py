from dataclasses import dataclass
from typing import List, Dict

@dataclass
class MNTEntry:

    name: str
    mdt_index: int
    params: List[str]


# Macro Name Table
MNT = []

# Macro Definition Table
MDT = []

# Fast lookup
MNT_MAP = {}

# Store ALA dynamically
ALA_TABLES = {}


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def tokenize(line):

    return line.strip().split()


def parse_macro_header(line):

    parts = line.strip().split(maxsplit=1)

    name = parts[0]

    params = []

    if len(parts) > 1:

        params = [p.strip() for p in parts[1].split(",")]

    return name, params


def replace_formal_params(line, params):

    for i, param in enumerate(params, start=1):

        line = line.replace(param, f"#{i}")

    return line


def substitute_actual_params(line, actual_args):

    for i, arg in enumerate(actual_args, start=1):

        line = line.replace(f"#{i}", arg)

    return line


def parse_macro_call(line):

    parts = line.strip().split(maxsplit=1)

    name = parts[0]

    args = []

    if len(parts) > 1:

        args = [a.strip() for a in parts[1].split(",")]

    return name, args


# =========================================================
# PASS 1
# =========================================================


def pass1(source_lines):

    intermediate_code = []

    i = 0

    while i < len(source_lines):

        line = source_lines[i].strip()

        # -------------------------------------------------
        # MACRO DEFINITION
        # -------------------------------------------------

        if line.startswith("MACRO"):

            parts = line.split(maxsplit=1)

            # ---------------------------------------------
            # Classical Format
            # MACRO ADD1 &ARG
            # ---------------------------------------------

            if len(parts) > 1:

                header = parts[1]

            # ---------------------------------------------
            # Old Format
            # MACRO
            # ADD1 &ARG
            # ---------------------------------------------

            else:

                i += 1
                header = source_lines[i].strip()

            macro_name, params = parse_macro_header(header)

            # Create MNT entry
            entry = MNTEntry(

                name=macro_name,
                mdt_index=len(MDT),
                params=params
            )

            MNT.append(entry)

            MNT_MAP[macro_name] = entry

            # Create ALA
            ALA_TABLES[macro_name] = {

                "formal": {},
                "actual": []
            }

            for idx, param in enumerate(params, start=1):

                ALA_TABLES[macro_name]["formal"][param] = f"#{idx}"

            # Store ONLY header
            MDT.append(replace_formal_params(header, params))

            # ---------------------------------------------
            # Move to first body line
            # ---------------------------------------------

            i += 1

            # ---------------------------------------------
            # STORE BODY
            # ---------------------------------------------

            while source_lines[i].strip() != "MEND":

                body_line = source_lines[i].strip()

                body_line = replace_formal_params(body_line, params)

                MDT.append(body_line)

                i += 1

            MDT.append("MEND")

        # -------------------------------------------------
        # NORMAL SOURCE CODE
        # -------------------------------------------------

        else:

            if line:
                intermediate_code.append(line)

        i += 1

    return intermediate_code
# =========================================================
# EXPAND MACRO
# =========================================================

def expand_macro(name, actual_args):

    entry = MNT_MAP[name]

    # Store actual ALA dynamically
    ALA_TABLES[name]["actual"].append(actual_args)

    idx = entry.mdt_index + 1

    while MDT[idx] != "MEND":

        line = MDT[idx]

        line = substitute_actual_params(line, actual_args)

        words = tokenize(line)

        # -------------------------------------------------
        # NESTED MACRO
        # -------------------------------------------------

        if words and words[0] in MNT_MAP:

            nested_name, nested_args = parse_macro_call(line)

            expand_macro(nested_name, nested_args)

        else:

            print(line)

        idx += 1


# =========================================================
# PASS 2
# =========================================================

def pass2(intermediate_code):

    print("\n================ PASS 2 OUTPUT ================\n")

    for line in intermediate_code:

        words = tokenize(line)

        if not words:
            continue

        macro_name = words[0]

        # -------------------------------------------------
        # MACRO CALL
        # -------------------------------------------------

        if macro_name in MNT_MAP:

            _, actual_args = parse_macro_call(line)

            expand_macro(macro_name, actual_args)

        else:

            print(line)


# =========================================================
# PRINT FUNCTIONS
# =========================================================

def print_mnt():

    print("\n================ MNT =================\n")

    print(f"{'Index':<10}{'Macro Name':<15}{'MDT Index':<15}")

    for i, entry in enumerate(MNT, start=1):

        print(f"{i:<10}{entry.name:<15}{entry.mdt_index:<15}")


def print_mdt():

    print("\n================ MDT =================\n")

    for i, line in enumerate(MDT):

        print(f"{i:<5}{line}")


def print_ala():

    print("\n================ ALA TABLES =================")

    for macro_name, ala in ALA_TABLES.items():

        print(f"\nMacro Name: {macro_name}")

        # -------------------------------------------------
        # FORMAL PARAMETERS
        # -------------------------------------------------

        print("\nFormal Parameter List")

        print(f"{'Parameter':<20}{'Position'}")

        for param, pos in ala["formal"].items():

            print(f"{param:<20}{pos}")

        # -------------------------------------------------
        # ACTUAL PARAMETERS
        # -------------------------------------------------

        if ala["actual"]:

            print("\nActual Parameter List")

            for call_no, actual_args in enumerate(ala["actual"], start=1):

                print(f"\nCall {call_no}")

                print(f"{'Argument':<20}{'Position'}")

                for idx, arg in enumerate(actual_args, start=1):

                    print(f"{arg:<20}#{idx}")


# =========================================================
# MAIN PROGRAM
# =========================================================

print("\n===== TWO PASS MACRO PROCESSOR =====\n")

print("Enter Program")
print("Type END to stop\n")

source_lines = []

while True:

    line = input()

    source_lines.append(line)
    
    if line.upper() == "END":
        break

# ---------------------------------------------------------
# PASS 1
# ---------------------------------------------------------

intermediate_code = pass1(source_lines)

print("\n================ PASS 1 OUTPUT ================\n")

for line in intermediate_code:

    print(line)

# ---------------------------------------------------------
# PRINT TABLES
# ---------------------------------------------------------

print_mnt()

print_mdt()

print_ala()

# ---------------------------------------------------------
# PASS 2
# ---------------------------------------------------------

pass2(intermediate_code)