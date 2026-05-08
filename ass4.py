import ply.lex as lex
import ply.yacc as yacc
import math

# ---------------- LEX ---------------- #

tokens = (
    'NUMBER',
    'PLUS', 'MINUS',
    'TIMES', 'DIVIDE',
    'POWER', 'MODULO',
    'LPAREN', 'RPAREN',
    'NAME', 'EQUALS'
)

# Operators
t_PLUS    = r'\+'
t_MINUS   = r'-'

# IMPORTANT:
# POWER must come before TIMES
t_POWER   = r'\*\*'
t_TIMES   = r'\*'

t_DIVIDE  = r'/'
t_MODULO  = r'%'

t_LPAREN  = r'\('
t_RPAREN  = r'\)'

t_EQUALS  = r'='

# Ignore spaces and tabs
t_ignore = " \t"


# Numbers
def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t


# Variable / Function names
def t_NAME(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    return t


# Error handling
def t_error(t):
    print("Illegal character:", t.value[0])
    t.lexer.skip(1)


# Build lexer
lexer = lex.lex()

# ---------------- YACC ---------------- #

# Symbol table for variables
names = {}

# Operator precedence
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MODULO'),
    ('right', 'POWER'),
)

# Assignment
def p_statement_assign(p):
    'statement : NAME EQUALS expression'

    names[p[1]] = p[3]

    print(f"{p[1]} = {p[3]}")


# Expression statement
def p_statement_expr(p):
    'statement : expression'

    print("Result =", p[1])


# Binary operations
def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | expression MODULO expression
                  | expression POWER expression'''

    if p[2] == '+':
        p[0] = p[1] + p[3]

    elif p[2] == '-':
        p[0] = p[1] - p[3]

    elif p[2] == '*':
        p[0] = p[1] * p[3]

    elif p[2] == '/':
        p[0] = p[1] / p[3]

    elif p[2] == '%':
        p[0] = p[1] % p[3]

    elif p[2] == '**':
        p[0] = p[1] ** p[3]


# Grouping using parentheses
def p_expression_group(p):
    'expression : LPAREN expression RPAREN'

    p[0] = p[2]


# Numbers
def p_expression_number(p):
    'expression : NUMBER'

    p[0] = p[1]


# Variables
def p_expression_name(p):
    'expression : NAME'

    try:
        p[0] = names[p[1]]

    except:
        print(f"Undefined variable '{p[1]}'")
        p[0] = 0


# Built-in math functions
def p_expression_func(p):
    'expression : NAME LPAREN expression RPAREN'

    try:
        func = getattr(math, p[1])

        p[0] = func(p[3])

    except:
        print(f"Unknown function '{p[1]}'")
        p[0] = 0


# Unary minus
def p_expression_uminus(p):
    'expression : MINUS expression %prec POWER'

    p[0] = -p[2]


# Syntax errors
def p_error(p):

    if p:
        print("Syntax error near:", p.value)

    else:
        print("Syntax error at EOF")


# Build parser
parser = yacc.yacc()

# ---------------- RUN ---------------- #

print("Arithmetic Expression Evaluator")
print("Type expressions or assignments")
print("Press CTRL + D to exit\n")

while True:

    try:
        s = input(">> ")

        if not s.strip():
            continue

        parser.parse(s)

    except EOFError:
        print("\nExiting...")
        break