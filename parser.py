import ply.yacc as yacc
from lexer import tokens
import lexer
import sys

VERBOSE = 1

class ParseErrors():
    def __init__(self):
        self.errors = []
        self.errors_count = 0

    def add_error(self, message):
        self.errors.append(message)
        self.errors_count += 1

# ==============================
# Programa principal
# ==============================
def p_program(p):
    'program : OPENTAG declaration_list CLOSETAG'
    pass

def p_declaration_list(p):
    '''declaration_list : declaration_list declaration
                        | declaration'''
    pass

def p_declaration(p):
    '''declaration : interface_declaration
                   | class_declaration
                   | function_declaration
                   | var_declaration
                   | statement'''
    pass

# ==============================
# Variables
# ==============================
def p_var_declaration(p):
    '''var_declaration : PRIVATE var_reference SEMICOLON
                       | PUBLIC var_reference SEMICOLON'''
    pass

def p_opt_initializer(p):
    '''opt_initializer : EQUAL expression
                       | empty'''
    pass

# ==============================
# Sentencias
# ==============================
def p_statement(p):
    '''statement : expression_statement
                 | compound_statement
                 | if_statement
                 | iteration_statement
                 | return_statement
                 | echo_statement
                 | SEMICOLON'''
    pass

def p_compound_statement(p):
    'compound_statement : CURLY_OPEN statement_list CURLY_CLOSE'
    pass

def p_statement_list(p):
    '''statement_list : statement_list statement
                      | empty'''
    pass

def p_expression_statement(p):
    'expression_statement : expression SEMICOLON'
    pass

# ==============================
# Bloques de miembros (clases/interfaces)
# ==============================
def p_member_block(p):
    'member_block : CURLY_OPEN member_list CURLY_CLOSE'
    pass

def p_member_list(p):
    '''member_list : member_list member_declaration
                   | empty'''
    pass

def p_member_declaration(p):
    '''member_declaration : function_declaration
                          | visibility var_reference opt_initializer SEMICOLON'''
    pass

def p_visibility(p):
    '''visibility : PUBLIC
                  | PRIVATE
                  | PROTECTED
                  | empty'''
    pass

# ==============================
# Condicionales
# ==============================
def p_if_statement(p):
    'if_statement : IF LBRACKET expression RBRACKET compound_statement else_part'
    pass

def p_else_part(p):
    '''else_part : ELSE compound_statement
                 | empty'''
    pass

# ==============================
# Ciclos
# ==============================
def p_iteration_statement(p):
    '''iteration_statement : WHILE LBRACKET expression RBRACKET statement
                           | FOR LBRACKET expression_statement expression_statement expression RBRACKET statement
                           | FOREACH LBRACKET var_reference AS variable RBRACKET statement
                           | FOREACH LBRACKET var_reference AS variable DOUBLE_ARROW variable RBRACKET statement'''
    pass

# ==============================
# Funciones
# ==============================
def p_function_declaration(p):
    '''function_declaration : visibility FUNCTION NAME LBRACKET params RBRACKET compound_statement
                            | visibility FUNCTION NAME LBRACKET params RBRACKET SEMICOLON'''
    pass

def p_params(p):
    '''params : param_list
              | empty'''
    pass

def p_param_list(p):
    '''param_list : param_list COMMA param
                  | param'''
    pass

def p_param(p):
    'param : ID'
    pass

# ==============================
# Clases
# ==============================
def p_class_declaration(p):
    '''class_declaration : CLASS NAME member_block
                         | CLASS NAME IMPLEMENTS NAME member_block'''
    pass

def p_var_reference(p):
    '''var_reference : variable
                     | var_reference OBJECT_OPERATOR ID
                     | var_reference OBJECT_OPERATOR NAME
                     | var_reference CLASP_OPEN expression CLASP_CLOSE'''
    pass


# ==============================
# Interfaces
# ==============================
def p_interface_declaration(p):
    'interface_declaration : INTERFACE NAME member_block'
    pass

# ==============================
# Retorno
# ==============================
def p_return_statement(p):
    '''return_statement : RETURN SEMICOLON
                        | RETURN expression SEMICOLON'''
    pass

# ==============================
# Expresiones
# ==============================
def p_expression(p):
    '''expression : assignment
                  | simple_expression
                  | var_reference
                  | array_literal '''
    pass

def p_assignment(p):
    'assignment : var_reference EQUAL expression'
    pass

# ==============================
# Variables y arreglos
# ==============================
def p_variable(p):
    'variable : ID'
    pass


# ==============================
# Expresiones simples
# ==============================
def p_simple_expression(p):
    '''simple_expression : additive_expression relop additive_expression
                         | additive_expression'''
    pass

def p_relop(p):
    '''relop : IS_GREATER_OR_EQUAL
             | IS_IDENTICAL
             | IS_NOT_EQUAL
             | IS_NOT_IDENTICAL
             | IS_SMALLER_OR_EQUAL
             | SMALLER
             | GREATER
             | ISEQUAL'''
    pass

def p_additive_expression(p):
    '''additive_expression : additive_expression addop term
                           | term
                           | term MINUSMINUS
                           | term PLUSPLUS'''
    pass

def p_addop(p):
    '''addop : PLUS
             | MINUS'''
    pass

def p_term(p):
    '''term : term mulop factor
            | factor'''
    pass

def p_mulop(p):
    '''mulop : MUL
             | DIVIDE'''
    pass

def p_factor(p):
    '''factor : LBRACKET expression RBRACKET
              | NUMBER
              | STRING
              | call'''
    pass

# ==============================
# Llamadas a funciones
# ==============================
def p_call(p):
    'call : NAME LBRACKET args RBRACKET'
    pass

def p_args(p):
    '''args : args_list
            | empty'''
    pass

def p_args_list(p):
    '''args_list : args_list COMMA expression
                 | expression'''
    pass

# ------------------------------------
# Arreglos literales
# ------------------------------------
def p_array_literal_empty(p):
    'array_literal : CLASP_OPEN CLASP_CLOSE'
    pass

def p_array_literal_values(p):
    'array_literal : CLASP_OPEN array_elements CLASP_CLOSE'
    pass

def p_array_elements_1(p):
    'array_elements : array_elements COMMA expression'
    pass

def p_array_elements_2(p):
    'array_elements : expression'
    pass


# ==============================
# Echo
# ==============================
def p_echo_statement(p):
    'echo_statement : ECHO expression SEMICOLON'
    pass

# ==============================
# Vacío
# ==============================
def p_empty(p):
    'empty :'
    pass

# ==============================
# Manejo de errores
# ==============================
tokens_error = (
    'SEMICOLON',
    'CURLY_CLOSE',
    # ... otros tokens ...
)

# ==============================
# Manejo de errores (MODO PÁNICO)
# ==============================
def p_error(p):
    if p is None:
        error_tracker.add_error("ERROR SINTACTICO: Fin de archivo inesperado.")
        return

    linea = p.lineno
    valor = p.value
    tipo = p.type
    error_tracker.add_error(f"ERROR SINTACTICO en linea {linea}: token inesperado '{valor}' (tipo: {tipo})")

    while True:
        # Obtener el siguiente token del lexer
        tok = parser.token()

        # Si no hay más tokens (fin de archivo) o si encontramos
        # un token de sincronización, paramos de descartar.
        if not tok:
            error_tracker.add_error("Se alcanzo el fin de archivo durante la recuperacion de error.")
            break

        if tok.type == 'SEMICOLON' or tok.type == 'CURLY_CLOSE':
            parser.errok()
            return tok

# ==============================
# Compilador principal
# ==============================
parser = yacc.yacc()

if __name__ == '__main__':
    if len(sys.argv) > 1:
        fin = sys.argv[1]
    else:
        fin = 'test.php'

    with open(fin, 'r') as f:
        data = f.read()

    try:
        error_tracker = ParseErrors()
        parser.parse(data, tracking=True)
        if error_tracker.errors_count == 0:
            print("[OK] El parser reconocio correctamente todo.")
        else:
            print(f"[ERROR] Se encontraron {error_tracker.errors_count - 1} errores de sintaxis.")
            for err in error_tracker.errors:
                print(err)
    except SyntaxError as e:
        print(e)
