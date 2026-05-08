import re

nouns        = {"dog", "cat", "city", "car", "tree", "boy", "girl"}
verbs        = {"run", "eat", "drive", "jump", "is", "are", "was"}
adjectives   = {"big", "small", "fast", "beautiful", "happy"}
adverbs      = {"quickly", "slowly", "happily"}
pronouns     = {"he", "she", "it", "they", "we", "i", "you"}
prepositions = {"in", "on", "at", "under", "over"}
conjunctions = {"and", "or", "but", "because"}
articles     = {"a", "an", "the"}

def classify_word(word):
    word = word.lower()

    if word in nouns:
        return "Noun"
    elif word in verbs:
        return "Verb"
    elif word in adjectives:
        return "Adjective"
    elif word in adverbs:
        return "Adverb"
    elif word in pronouns:
        return "Pronoun"
    elif word in prepositions:
        return "Preposition"
    elif word in conjunctions:
        return "Conjunction"
    elif word in articles:
        return "Article"
    else:
        return "Unknown"


# Symbol Table
symbol_table = {}

def insert_symbol(word, pos, line_no):
    key = word.lower()

    if key in symbol_table:
        symbol_table[key]["count"] += 1

        if line_no not in symbol_table[key]["lines"]:
            symbol_table[key]["lines"].append(line_no)

    else:
        symbol_table[key] = {
            "pos": pos,
            "count": 1,
            "lines": [line_no]
        }


def lookup_symbol(word):
    return symbol_table.get(word.lower())


def display_symbol_table():

    print("\n--- Symbol Table ---")

    print(f"{'Word':<15} {'POS':<15} {'Count':<8} {'Lines'}")
    print("-" * 50)

    for word, info in symbol_table.items():

        print(
            f"{word:<15} "
            f"{info['pos']:<15} "
            f"{info['count']:<8} "
            f"{info['lines']}"
        )


def lexical_analyzer(text):

    lines = text.split('\n')

    print("\n--- Lexical Analysis ---")
    print(f"{'Word':<15} {'Part of Speech':<15} {'Status'}")
    print("-" * 50)

    for line_no, line in enumerate(lines, start=1):

        tokens = re.findall(r'\w+', line)

        for token in tokens:

            pos = classify_word(token)

            existing = lookup_symbol(token)

            status = "Found in table" if existing else "New"

            insert_symbol(token, pos, line_no)

            print(f"{token:<15} {pos:<15} {status}")

    display_symbol_table()


# Multi-line input
print("Enter multiple lines (type END to finish):")

lines = []

while True:

    line = input()

    if line.upper() == "END":
        break

    lines.append(line)

text = "\n".join(lines)

lexical_analyzer(text)