"""
Análisis Semántico para Mini-PHP
Realiza validaciones de tipos, declaraciones y compatibilidad semántica
"""

import ply.yacc as yacc
from lexer import tokens
import lexer
import sys
from typing import Dict, List, Set, Tuple, Optional


# ==============================
# Tabla de Símbolos
# ==============================
class Symbol:
    """Representa un símbolo en la tabla de símbolos"""
    def __init__(self, name: str, symbol_type: str, scope: str, line: int):
        self.name = name
        self.symbol_type = symbol_type  # 'variable', 'function', 'class', 'interface'
        self.scope = scope
        self.line = line
        self.defined = False
        self.defined_line: Optional[int] = None
        self.used = False
        self.value = None

    def set_value(self, value):
        """Establece el valor del símbolo"""
        self.value = value


class SymbolTable:
    """Administra la tabla de símbolos con soporte para scopes"""
    def __init__(self):
        self.symbols: Dict[str, List[Symbol]] = {}
        self.current_scope = 'global'
        self.scopes: List[str] = ['global']
        self.scope_counter = 0

    def push_scope(self, scope_name: str = None):
        """Crea un nuevo scope"""
        if scope_name is None:
            scope_name = f'scope_{self.scope_counter}'
            self.scope_counter += 1
        self.current_scope = scope_name
        self.scopes.append(scope_name)

    def pop_scope(self):
        """Sale del scope actual"""
        if len(self.scopes) > 1:
            self.scopes.pop()
            self.current_scope = self.scopes[-1]

    def add_symbol(self, name: str, symbol_type: str, line: int):
        """Añade un símbolo a la tabla"""
        if name not in self.symbols:
            self.symbols[name] = []

        symbol = Symbol(name, symbol_type, self.current_scope, line)
        self.symbols[name].append(symbol)
        return symbol

    def lookup_symbol(self, name: str) -> Optional[Symbol]:
        """Busca un símbolo en el scope actual y padres"""
        if name in self.symbols:
            # Buscar el símbolo más reciente que esté en el scope actual o en sus padres
            for sym in reversed(self.symbols[name]):
                if sym.scope in self.scopes:
                    return sym
        return None

    def mark_defined(self, name: str):
        """Marca un símbolo como definido"""
        if name in self.symbols and self.symbols[name]:
            self.symbols[name][-1].defined = True
            # registrar la línea de definición si no existe
            if getattr(self.symbols[name][-1], 'defined_line', None) is None:
                self.symbols[name][-1].defined_line = self.symbols[name][-1].line

    def mark_used(self, name: str):
        """Marca un símbolo como usado"""
        if name in self.symbols and self.symbols[name]:
            self.symbols[name][-1].used = True

    def set_value(self, name: str, value):
        """Establece el valor de un símbolo"""
        if name in self.symbols and self.symbols[name]:
            self.symbols[name][-1].set_value(value)


# ==============================
# Tabla de Tipos
# ==============================
class ClassInfo:
    """Información sobre una clase"""
    def __init__(self, name: str, implements: List[str] = None):
        self.name = name
        self.implements = implements or []
        self.methods: Dict[str, Tuple[str, List[str]]] = {}  # method_name -> (return_type, param_types)
        self.properties: Dict[str, str] = {}  # property_name -> type
        self.abstract_methods: Set[str] = set()

    def add_method(self, name: str, return_type: str, params: List[str], is_abstract: bool = False):
        """Añade un método a la clase"""
        self.methods[name] = (return_type, params)
        if is_abstract:
            self.abstract_methods.add(name)

    def add_property(self, name: str, prop_type: str):
        """Añade una propiedad a la clase"""
        self.properties[name] = prop_type

    def has_method(self, name: str) -> bool:
        """Verifica si la clase tiene un método"""
        return name in self.methods

    def get_method(self, name: str) -> Optional[Tuple[str, List[str]]]:
        """Obtiene información de un método"""
        return self.methods.get(name)


class InterfaceInfo:
    """Información sobre una interfaz"""
    def __init__(self, name: str):
        self.name = name
        self.methods: Dict[str, Tuple[str, List[str]]] = {}  # method_name -> (return_type, param_types)

    def add_method(self, name: str, return_type: str, params: List[str]):
        """Añade un método abstracto a la interfaz"""
        self.methods[name] = (return_type, params)

    def has_method(self, name: str) -> bool:
        """Verifica si la interfaz tiene un método"""
        return name in self.methods

    def get_methods(self) -> Set[str]:
        """Retorna todos los métodos de la interfaz"""
        return set(self.methods.keys())


# ==============================
# Analizador Semántico
# ==============================
class SemanticAnalyzer:
    """Realiza análisis semántico del código"""
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.classes: Dict[str, ClassInfo] = {}
        self.interfaces: Dict[str, InterfaceInfo] = {}
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.current_class: Optional[str] = None
        self.current_function: Optional[str] = None
        self.current_return_type: Optional[str] = None
        self.pending_function: Optional[str] = None
        # Registrar funciones incorporadas (builtins)
        for builtin in ['strtoupper', 'str_replace', 'echo', 'print']:
            s = self.symbol_table.add_symbol(builtin, 'function', 0)
            self.symbol_table.mark_defined(builtin)

    def add_error(self, line: int, message: str):
        """Añade un error semántico"""
        self.errors.append(f"ERROR SEMANTICO en linea {line}: {message}")

    def add_warning(self, line: int, message: str):
        """Añade una advertencia"""
        self.warnings.append(f"ADVERTENCIA en linea {line}: {message}")

    def register_class(self, name: str, interfaces: List[str] = None):
        """Registra una nueva clase"""
        if name in self.classes:
            self.add_error(0, f"Clase '{name}' ya está definida")
            return

        self.classes[name] = ClassInfo(name, interfaces)
        self.current_class = name

    def register_interface(self, name: str):
        """Registra una nueva interfaz"""
        if name in self.interfaces:
            self.add_error(0, f"Interfaz '{name}' ya está definida")
            return

        self.interfaces[name] = InterfaceInfo(name)

    def validate_class_implements_interface(self, class_name: str, interface_name: str, line: int):
        """Valida que una clase implemente todos los métodos de una interfaz"""
        if interface_name not in self.interfaces:
            self.add_error(line, f"Interfaz '{interface_name}' no existe")
            return

        interface = self.interfaces[interface_name]
        class_info = self.classes.get(class_name)

        if not class_info:
            self.add_error(line, f"Clase '{class_name}' no existe")
            return

        required_methods = interface.get_methods()
        implemented_methods = set(class_info.methods.keys())

        for method in required_methods:
            if method not in implemented_methods:
                self.add_error(line,
                    f"Clase '{class_name}' no implementa el método requerido '{method}' de la interfaz '{interface_name}'")
            else:
                # Validar firma del método
                if_method_sig = interface.methods[method]
                class_method_sig = class_info.methods[method]

                # Comparar número de parámetros
                if len(if_method_sig[1]) != len(class_method_sig[1]):
                    self.add_error(line,
                        f"Método '{method}' en clase '{class_name}' tiene firma diferente a la de la interfaz '{interface_name}'")

    def add_method_to_class(self, class_name: str, method_name: str,
                           return_type: str, params: List[str]):
        """Añade un método a una clase"""
        if class_name not in self.classes:
            self.add_error(0, f"Clase '{class_name}' no existe")
            return

        self.classes[class_name].add_method(method_name, return_type, params)

    def add_method_to_interface(self, interface_name: str, method_name: str,
                               return_type: str, params: List[str]):
        """Añade un método a una interfaz"""
        if interface_name not in self.interfaces:
            self.add_error(0, f"Interfaz '{interface_name}' no existe")
            return

        self.interfaces[interface_name].add_method(method_name, return_type, params)

    def declare_variable(self, name: str, var_type: str, line: int):
        """Declara una variable"""
        symbol = self.symbol_table.lookup_symbol(name)
        if symbol and symbol.defined and symbol.scope == self.symbol_table.current_scope:
            self.add_warning(line, f"Variable '{name}' ya está declarada")
            return

        self.symbol_table.add_symbol(name, var_type, line)
        self.symbol_table.mark_defined(name)

    def use_variable(self, name: str, line: int) -> bool:
        """Marca una variable como usada y verifica que esté declarada"""
        symbol = self.symbol_table.lookup_symbol(name)
        if not symbol:
            # Crear placeholder: uso antes de declaración (orden lógico)
            placeholder = self.symbol_table.add_symbol(name, 'variable', line)
            placeholder.used = True
            self.add_warning(line, f"Uso de variable '{name}' antes de su declaración (orden lógico)")
            return False

        # Si existe pero no está definida aún, marcar aviso de orden lógico
        if not symbol.defined:
            self.add_warning(line, f"Uso de variable '{name}' antes de su definición (orden lógico)")

        self.symbol_table.mark_used(name)
        return True

    def call_function(self, name: str, line: int) -> bool:
        """Verifica que una función exista"""
        symbol = self.symbol_table.lookup_symbol(name)
        if not symbol:
            # placeholder para función usada antes de declararse
            placeholder = self.symbol_table.add_symbol(name, 'function', line)
            placeholder.used = True
            self.add_warning(line, f"Uso de función '{name}' antes de su declaración (orden lógico)")
            return False

        if symbol.symbol_type != 'function':
            self.add_error(line, f"Símbolo '{name}' no es una función")
            return False

        if not symbol.defined:
            self.add_warning(line, f"Llamada a función '{name}' antes de su definición (orden lógico)")

        return True

    def get_unused_symbols(self) -> List[Symbol]:
        """Retorna todos los símbolos declarados pero no usados"""
        unused = []
        for symbols in self.symbol_table.symbols.values():
            for symbol in symbols:
                if symbol.defined and not symbol.used and symbol.symbol_type == 'variable':
                    unused.append(symbol)
        return unused

    def extract_value(self, expression):
        """Extrae el valor literal de una expresión"""
        if expression is None:
            return None

        # Si es una tupla, analizar según el tipo
        if isinstance(expression, tuple):
            if expression[0] == 'number':
                return expression[1]
            elif expression[0] == 'string':
                return expression[1]
            elif expression[0] == 'array':
                return 'array'
            elif expression[0] == 'binary_op':
                # Evaluar operaciones binarias
                left = self.extract_value(expression[2])
                right = self.extract_value(expression[3])
                op = expression[1]

                if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                    if op == '+':
                        return left + right
                    elif op == '-':
                        return left - right
                    elif op == '*':
                        return left * right
                    elif op == '/':
                        return left / right if right != 0 else None
                return None
            elif expression[0] == 'function_call':
                # If builtin and argument literals, attempt to compute result for common builtins
                fname = expression[1]
                args = expression[2]
                if fname == 'strtoupper' and args:
                    val = self.extract_value(args[0])
                    if isinstance(val, str):
                        return val.upper()
                # Default: represent as call
                return f"call({expression[1]})"
            elif expression[0] == 'new':
                # new object: ('new', className, args)
                classname = expression[1]
                return f"object:{classname}"

        # Si es un número directo
        if isinstance(expression, (int, float)):
            return expression

        # Si es una cadena directa
        if isinstance(expression, str) and not expression.startswith('$'):
            return expression

        return None

    def push_scope(self, scope_name: str = None):
        """Crea un nuevo scope"""
        self.symbol_table.push_scope(scope_name)

    def pop_scope(self):
        """Sale del scope actual"""
        self.symbol_table.pop_scope()

    def print_table_of_symbols(self, filename: str = None):
        """Imprime la tabla de símbolos en formato profesional.
        Si se proporciona `filename`, lo muestra en el encabezado para indicar el test.
        """
        print("\n" + "="*120)
        if filename:
            print(f"TABLA DE SIMBOLOS - {filename}")
        else:
            print("TABLA DE SIMBOLOS")
        print("="*120)

        if not self.symbol_table.symbols:
            print("(vacía)")
            print("="*120)
            return

        # Encabezado de la tabla
        print(f"{'Nombre':<20} | {'Tipo':<12} | {'Direccion de Memoria':<20} | {'Alcance':<15} | {'Valor':<30}")
        print("-"*120)

        # Recopilar todos los símbolos
        all_symbols = []
        for name, symbols_list in self.symbol_table.symbols.items():
            for symbol in symbols_list:
                # Generar dirección de memoria simulada
                memory_addr = f"0x{id(symbol):016x}"
                # Obtener valor (si existe)
                if symbol.value is not None:
                    value = str(symbol.value)
                else:
                    value = "-"

                all_symbols.append({
                    'nombre': name,
                    'tipo': symbol.symbol_type,
                    'memoria': memory_addr,
                    'alcance': symbol.scope,
                    'valor': value[:25]
                })

        # Ordenar por nombre
        all_symbols.sort(key=lambda x: x['nombre'])

        # Mostrar símbolos
        for sym in all_symbols:
            print(f"{sym['nombre']:<20} | {sym['tipo']:<12} | {sym['memoria']:<20} | {sym['alcance']:<15} | {sym['valor']:<30}")

        print("="*120)

    def print_report(self):
        """Imprime un reporte de errores y advertencias"""
        if self.errors:
            print(f"\n[ERRORES SEMANTICOS] Se encontraron {len(self.errors)} errores:")
            for error in self.errors:
                print(f"  {error}")

        if self.warnings:
            print(f"\n[ADVERTENCIAS] Se encontraron {len(self.warnings)} advertencias:")
            for warning in self.warnings:
                print(f"  {warning}")

        if not self.errors and not self.warnings:
            print("\n[OK] No se encontraron errores semánticos.")


# ==============================
# Variables globales
# ==============================
semantic_analyzer = SemanticAnalyzer()


# ==============================
# Reglas de la Gramática con Acciones Semánticas
# ==============================

def p_program(p):
    'program : OPENTAG declaration_list CLOSETAG'
    p[0] = ('program', p[2])


def p_declaration_list(p):
    '''declaration_list : declaration_list declaration
                        | declaration'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[2]]


def p_declaration(p):
    '''declaration : interface_declaration
                   | class_declaration
                   | function_declaration
                   | var_declaration
                   | statement'''
    p[0] = p[1]


# ==============================
# Variables
# ==============================
def p_var_declaration(p):
    '''var_declaration : PRIVATE ID opt_initializer SEMICOLON
                       | PUBLIC ID opt_initializer SEMICOLON
                       | PROTECTED ID opt_initializer SEMICOLON
                       | STATIC ID opt_initializer SEMICOLON
                       | READONLY ID opt_initializer SEMICOLON'''
    visibility = p[1]
    var_name = p[2]
    initializer = p[3]

    if isinstance(var_name, str):
        semantic_analyzer.declare_variable(var_name, 'mixed', p.lineno(1))
        # Guardar valor si hay inicializador
        if initializer is not None:
            value = semantic_analyzer.extract_value(initializer)
            semantic_analyzer.symbol_table.set_value(var_name, value)

    p[0] = ('var_declaration', visibility, var_name, initializer)


def p_opt_initializer(p):
    '''opt_initializer : EQUAL expression
                       | empty'''
    if len(p) == 2:
        p[0] = None
    else:
        p[0] = p[2]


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
    if len(p) == 2:
        if isinstance(p[1], str) and p[1] == ';':
            p[0] = ('empty_statement',)
        else:
            p[0] = p[1]
    else:
        p[0] = p[1]


def p_compound_statement(p):
    'compound_statement : CURLY_OPEN statement_list CURLY_CLOSE'
    p[0] = ('compound_statement', p[2])


def p_statement_list(p):
    '''statement_list : statement_list statement
                      | empty'''
    if len(p) == 2:
        p[0] = []
    else:
        p[0] = p[1] + [p[2]]


def p_expression_statement(p):
    'expression_statement : expression SEMICOLON'
    p[0] = ('expression_statement', p[1])


# ==============================
# Bloques de miembros (clases/interfaces)
# ==============================
def p_member_block(p):
    'member_block : CURLY_OPEN member_list CURLY_CLOSE'
    p[0] = p[2]


def p_member_list(p):
    '''member_list : member_list member_declaration
                   | empty'''
    if len(p) == 2:
        p[0] = []
    else:
        p[0] = p[1] + [p[2]]


def p_member_declaration(p):
    '''member_declaration : function_declaration
                          | visibility ID opt_initializer SEMICOLON'''
    if len(p) == 2:
        p[0] = p[1]
        # Si es declaración de función dentro de clase, agregar como método en la clase
        if isinstance(p[1], tuple) and p[1][0] == 'function_declaration':
            func_name = p[1][2]
            params = p[1][3]
            # intentar inferir el scope de la clase
            class_scope = semantic_analyzer.symbol_table.current_scope
            if class_scope.startswith('class_'):
                class_name = class_scope.split('_', 1)[1]
                semantic_analyzer.add_method_to_class(class_name, func_name, 'mixed', params)
            elif semantic_analyzer.current_class:
                semantic_analyzer.add_method_to_class(semantic_analyzer.current_class, func_name, 'mixed', params)
    else:
        visibility = p[1]
        var_name = p[2]
        initializer = p[3]

        if isinstance(var_name, str):
            semantic_analyzer.declare_variable(var_name, 'mixed', p.lineno(1))
            if initializer is not None:
                value = semantic_analyzer.extract_value(initializer)
                semantic_analyzer.symbol_table.set_value(var_name, value)

        p[0] = ('member_var', visibility, var_name, initializer)


def p_visibility(p):
    '''visibility : PUBLIC
                  | PRIVATE
                  | PROTECTED
                  | empty'''
    if len(p) == 2:
        p[0] = p[1] if p[1] is not None else 'public'
    else:
        p[0] = p[1]


# ==============================
# Condicionales
# ==============================
def p_if_statement(p):
    'if_statement : IF LBRACKET expression RBRACKET compound_statement else_part'
    condition = p[3]
    then_stmt = p[5]
    else_stmt = p[6]

    p[0] = ('if_statement', condition, then_stmt, else_stmt)


def p_else_part(p):
    '''else_part : ELSE compound_statement
                 | empty'''
    if len(p) == 2:
        p[0] = None
    else:
        p[0] = p[2]


# ==============================
# Ciclos
# ==============================
def p_iteration_statement(p):
    '''iteration_statement : WHILE LBRACKET expression RBRACKET statement
                           | FOR LBRACKET expression_statement expression_statement expression RBRACKET statement
                           | FOREACH LBRACKET var_reference AS variable RBRACKET statement
                           | FOREACH LBRACKET var_reference AS variable DOUBLE_ARROW variable RBRACKET statement'''
    if len(p) == 6:
        # WHILE
        p[0] = ('while_loop', p[3], p[5])
    elif len(p) == 8:
        # FOR
        p[0] = ('for_loop', p[3], p[4], p[5], p[7])
    elif len(p) == 9:
        # FOREACH simple
        p[0] = ('foreach_loop', p[3], p[5], None, p[7])
    else:
        # FOREACH con key-value
        p[0] = ('foreach_loop', p[3], p[5], p[7], p[9])


# ==============================
# Funciones
# ==============================
def p_function_declaration(p):
    '''function_declaration : function_head push_func_scope LBRACKET params RBRACKET compound_statement pop_func_scope
                            | function_head push_func_scope LBRACKET params RBRACKET SEMICOLON pop_func_scope'''
    func_name = p[1]
    params = p[4] if p[4] else []

    # Registrar la función / método
    if semantic_analyzer.current_class:
        # Método dentro de una clase
        class_name = semantic_analyzer.current_class
        semantic_analyzer.add_method_to_class(class_name, func_name, 'mixed', params)
        symbol = semantic_analyzer.symbol_table.add_symbol(func_name, 'function', p.lineno(1))
        # marcar como definido y en scope de clase
        symbol.scope = f"class_{class_name}"
        semantic_analyzer.symbol_table.mark_defined(func_name)
        semantic_analyzer.current_function = func_name
        # declarar parámetros en el scope de la función
        for param in params:
            if isinstance(param, str):
                semantic_analyzer.declare_variable(param, 'mixed', p.lineno(1))
        # declarar $this automáticamente dentro del método
        semantic_analyzer.declare_variable('$this', f'class:{class_name}', p.lineno(1))
        semantic_analyzer.symbol_table.set_value('$this', f"object:{class_name}")
        semantic_analyzer.symbol_table.set_value('$this', f"object:{class_name}")
    else:
        symbol = semantic_analyzer.symbol_table.add_symbol(func_name, 'function', p.lineno(1))
        semantic_analyzer.symbol_table.mark_defined(func_name)
        semantic_analyzer.current_function = func_name
        for param in params:
            if isinstance(param, str):
                semantic_analyzer.declare_variable(param, 'mixed', p.lineno(1))

    if len(p) == 8:
        p[0] = ('function_declaration', p[1], func_name, params, p[7])
    else:
        p[0] = ('function_declaration', p[1], func_name, params, None)


def p_params(p):
    '''params : param_list
              | empty'''
    if len(p) == 2:
        p[0] = p[1] if p[1] is not None else []
    else:
        p[0] = p[1]


def p_param_list(p):
    '''param_list : param_list COMMA param
                  | param'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]


def p_param(p):
    'param : ID'
    param_name = p[1]
    # Declarar parámetro en el scope actual (debe ser scope de función)
    semantic_analyzer.declare_variable(param_name, 'mixed', p.lineno(1))
    p[0] = param_name


def p_function_head(p):
    'function_head : visibility FUNCTION NAME'
    func_name = p[3]
    semantic_analyzer.pending_function = func_name
    p[0] = func_name


def p_push_func_scope(p):
    'push_func_scope :'
    # Push the function scope using the pending function name
    func_name = semantic_analyzer.pending_function
    if func_name:
        semantic_analyzer.current_function = func_name
        if semantic_analyzer.current_class:
            # method in class
            class_name = semantic_analyzer.current_class
            semantic_analyzer.push_scope(f"{class_name}.function_{func_name}")
            # declare $this
            semantic_analyzer.declare_variable('$this', f'class:{class_name}', 0)
            semantic_analyzer.symbol_table.set_value('$this', f"object:{class_name}")
        else:
            semantic_analyzer.push_scope(f"function_{func_name}")
    # Clear pending function
    semantic_analyzer.pending_function = None


def p_pop_func_scope(p):
    'pop_func_scope :'
    # Pop the current function scope
    semantic_analyzer.pop_scope()


# ==============================
# Clases - Acciones auxiliares
# ==============================
def p_set_current_class(p):
    'set_current_class : CLASS NAME'
    class_name = p[2]
    semantic_analyzer.register_class(class_name)
    semantic_analyzer.push_scope(f"class_{class_name}")
    p[0] = class_name


def p_set_current_class_interface(p):
    'set_current_class_interface : CLASS NAME IMPLEMENTS NAME'
    class_name = p[2]
    interface_name = p[4]
    semantic_analyzer.register_class(class_name, [interface_name])
    semantic_analyzer.push_scope(f"class_{class_name}")
    p[0] = (class_name, interface_name)


# ==============================
# Clases
# ==============================
def p_class_declaration(p):
    '''class_declaration : set_current_class member_block
                         | set_current_class_interface member_block'''
    if len(p) == 3:
        class_info = p[1]
        members = p[2]

        if isinstance(class_info, tuple):
            # Clase con interfaz
            class_name, interface_name = class_info
            # Validar que la clase implementa la interfaz
            try:
                semantic_analyzer.validate_class_implements_interface(class_name, interface_name, p.lineno(1))
            except Exception:
                pass
        else:
            # Clase sin interfaz
            class_name = class_info
            interface_name = None

        # Limpiar current_class
        semantic_analyzer.current_class = None
        # Salir scope de clase
        semantic_analyzer.pop_scope()
        p[0] = ('class_declaration', class_name, members)


def p_var_reference(p):
    '''var_reference : variable
                     | var_reference OBJECT_OPERATOR ID
                     | var_reference OBJECT_OPERATOR NAME
                     | var_reference CLASP_OPEN expression CLASP_CLOSE'''
    if len(p) == 2:
        p[0] = p[1]
    elif len(p) == 4:
        # Acceso a propiedad/método
        p[0] = ('var_reference', p[1], '->', p[3])
    else:
        # Acceso a array
        p[0] = ('array_access', p[1], p[3])


# ==============================
# Interfaces
# ==============================
def p_set_current_interface(p):
    'set_current_interface : INTERFACE NAME'
    interface_name = p[2]
    semantic_analyzer.register_interface(interface_name)
    semantic_analyzer.push_scope(f"interface_{interface_name}")
    p[0] = interface_name


def p_interface_declaration(p):
    'interface_declaration : set_current_interface member_block'
    interface_name = p[1]
    members = p[2]

    # Procesar miembros (solo métodos en interfaces)
    for member in members:
        if member and isinstance(member, tuple) and member[0] == 'function_declaration':
            func_name = member[2]
            params = member[3]
            semantic_analyzer.add_method_to_interface(
                interface_name, func_name, 'mixed', params
            )

    semantic_analyzer.current_class = None
    semantic_analyzer.pop_scope()
    p[0] = ('interface_declaration', interface_name, members)


# ==============================
# Retorno
# ==============================
def p_return_statement(p):
    '''return_statement : RETURN SEMICOLON
                        | RETURN expression SEMICOLON'''
    if len(p) == 3:
        p[0] = ('return_statement', None)
    else:
        p[0] = ('return_statement', p[2])


# ==============================
# Expresiones
# ==============================
def p_expression(p):
    '''expression : assignment
                  | simple_expression
                  | var_reference
                  | array_literal
                  | new_object
                  | CLONE var_reference'''
    p[0] = p[1]


def p_new_object(p):
    'new_object : NEW NAME LBRACKET args RBRACKET'
    classname = p[2]
    p[0] = ('new', classname, p[4])
    # Detectar instanciación antes de la declaración de la clase (orden lógico)
    if classname not in semantic_analyzer.classes:
        # Crear placeholder en tabla de símbolos para la clase si no existe
        sym = semantic_analyzer.symbol_table.lookup_symbol(classname)
        if not sym:
            placeholder = semantic_analyzer.symbol_table.add_symbol(classname, 'class', p.lineno(2))
            placeholder.used = True
        semantic_analyzer.add_warning(p.lineno(2), f"Instanciación de clase '{classname}' antes de su declaración (orden lógico)")


def p_lvalue(p):
    'lvalue : ID'
    p[0] = p[1]


def p_assignment(p):
    '''assignment : lvalue EQUAL expression
                  | var_reference EQUAL expression'''
    var_name = p[1]
    expression_value = p[3]

    # Validar que la variable existe
    if isinstance(var_name, str):
        semantic_analyzer.declare_variable(var_name, 'mixed', p.lineno(1))
        semantic_analyzer.use_variable(var_name, p.lineno(1))

        # Extraer y guardar el valor de la expresión
        value = semantic_analyzer.extract_value(expression_value)
        semantic_analyzer.symbol_table.set_value(var_name, value)

    p[0] = ('assignment', var_name, expression_value)

    # Manejar asignaciones a propiedades (ej: $this->prop = ...)
    if isinstance(var_name, tuple) and var_name[0] == 'var_reference':
        if len(var_name) >= 4 and var_name[2] == '->':
            owner = var_name[1]
            prop = var_name[3]
            # Si el owner es $this, buscar en scope de clase y asignar
            if isinstance(owner, str) and owner == '$this' and semantic_analyzer.current_class:
                value = semantic_analyzer.extract_value(expression_value)
                # Intentar buscar la propiedad en la tabla de símbolos
                sym = semantic_analyzer.symbol_table.lookup_symbol(prop)
                if sym and sym.scope.startswith('class_'):
                    semantic_analyzer.symbol_table.set_value(prop, value)
                else:
                    semantic_analyzer.add_error(p.lineno(1), f"Propiedad '{prop}' no declarada en la clase '{semantic_analyzer.current_class}'")


# ==============================
# Variables y arreglos
# ==============================
def p_variable(p):
    'variable : ID'
    var_name = p[1]

    # Validar que la variable está declarada
    semantic_analyzer.use_variable(var_name, p.lineno(1))

    p[0] = var_name


# ==============================
# Expresiones simples
# ==============================
def p_simple_expression(p):
    '''simple_expression : additive_expression relop additive_expression
                         | additive_expression'''
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = ('binary_op', p[2], p[1], p[3])


def p_relop(p):
    '''relop : IS_GREATER_OR_EQUAL
             | IS_IDENTICAL
             | IS_NOT_EQUAL
             | IS_NOT_IDENTICAL
             | IS_SMALLER_OR_EQUAL
             | SMALLER
             | GREATER
             | ISEQUAL'''
    p[0] = p[1]


def p_additive_expression(p):
    '''additive_expression : additive_expression addop term
                           | term
                           | term MINUSMINUS
                           | term PLUSPLUS'''
    if len(p) == 2:
        p[0] = p[1]
    elif len(p) == 3:
        # Post-increment/decrement
        p[0] = ('postfix_op', p[2], p[1])
    else:
        # Create binary op node
        p[0] = ('binary_op', p[2], p[1], p[3])

        # Semantic check: numeric + string (and viceversa) is invalid
        try:
            op = p[2]
            if op == '+':
                left_val = semantic_analyzer.extract_value(p[1])
                right_val = semantic_analyzer.extract_value(p[3])
                if (isinstance(left_val, (int, float)) and isinstance(right_val, str)) or \
                   (isinstance(right_val, (int, float)) and isinstance(left_val, str)):
                    semantic_analyzer.add_error(p.lineno(2), "Operacion invalida: suma entre numero y cadena")
        except Exception:
            pass


def p_addop(p):
    '''addop : PLUS
             | MINUS'''
    p[0] = p[1]


def p_term(p):
    '''term : term mulop factor
            | factor'''
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = ('binary_op', p[2], p[1], p[3])

        # Semantic check: multiplication/division with strings is invalid
        try:
            op = p[2]
            if op in ('*', '/'):
                left_val = semantic_analyzer.extract_value(p[1])
                right_val = semantic_analyzer.extract_value(p[3])
                if isinstance(left_val, str) or isinstance(right_val, str):
                    semantic_analyzer.add_error(p.lineno(2), f"Operación inválida: '{op}' con cadena y número")
        except Exception:
            pass


def p_mulop(p):
    '''mulop : MUL
             | DIVIDE'''
    p[0] = p[1]


def p_factor(p):
    '''factor : LBRACKET expression RBRACKET
              | NUMBER
              | STRING
              | call
              | var_reference'''
    if len(p) == 2:
        if isinstance(p[1], float):
            p[0] = ('number', p[1])
        elif isinstance(p[1], str):
            p[0] = ('string', p[1])
        else:
            p[0] = p[1]
    else:
        p[0] = ('parenthesized', p[2])


# ==============================
# Llamadas a funciones
# ==============================
def p_call(p):
    '''call : NAME LBRACKET args RBRACKET
            | var_reference LBRACKET args RBRACKET
            | INCLUDE LBRACKET expression RBRACKET
            | INCLUDE_ONCE LBRACKET expression RBRACKET
            | REQUIRE LBRACKET expression RBRACKET
            | REQUIRE_ONCE LBRACKET expression RBRACKET'''
    if len(p) == 5 and isinstance(p[1], str):
        func_name = p[1]
        # Validar que la función existe
        semantic_analyzer.call_function(func_name, p.lineno(1))
        args = p[3] if p[3] else []
        p[0] = ('function_call', func_name, args)
    elif len(p) == 5 and isinstance(p[1], tuple):
        # Método en objeto/variable: var_reference(args)
        var_ref = p[1]
        args = p[3] if p[3] else []
        # var_ref is expected ('var_reference', owner, '->', member)
        if isinstance(var_ref, tuple) and var_ref[0] == 'var_reference' and var_ref[2] == '->':
            owner = var_ref[1]
            method = var_ref[3]
            # Validar método en clase
            # Si owner es $this, usar current_class
            if isinstance(owner, str) and owner == '$this' and semantic_analyzer.current_class:
                class_name = semantic_analyzer.current_class
            else:
                # buscar tipo del owner
                sym = semantic_analyzer.symbol_table.lookup_symbol(owner)
                class_name = None
                if sym and sym.value and isinstance(sym.value, str) and sym.value.startswith('object:'):
                    class_name = sym.value.split(':', 1)[1]
            if class_name:
                # Verificar que la clase existe y tiene el método
                if class_name not in semantic_analyzer.classes or not semantic_analyzer.classes[class_name].has_method(method):
                    semantic_analyzer.add_error(p.lineno(1), f"Método '{method}' no encontrado en la clase '{class_name}'")
            else:
                semantic_analyzer.add_error(p.lineno(1), f"Objeto '{owner}' no está instanciado o tipo desconocido")
            p[0] = ('method_call', owner, method, args)
    else:
        # includes - treat as function call for now
        func_name = p[1]
        args = [p[3]] if len(p) >= 4 else []
        p[0] = ('function_call', func_name, args)


def p_args(p):
    '''args : args_list
            | empty'''
    if len(p) == 2:
        p[0] = p[1] if p[1] is not None else []
    else:
        p[0] = p[1]


def p_args_list(p):
    '''args_list : args_list COMMA expression
                 | expression'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]


# ==============================
# Arreglos literales
# ==============================
def p_array_literal_empty(p):
    'array_literal : CLASP_OPEN CLASP_CLOSE'
    p[0] = ('array', [])


def p_array_literal_values(p):
    'array_literal : CLASP_OPEN array_elements CLASP_CLOSE'
    p[0] = ('array', p[2])


def p_array_elements_1(p):
    'array_elements : array_elements COMMA expression'
    p[0] = p[1] + [p[3]]


def p_array_elements_2(p):
    'array_elements : expression'
    p[0] = [p[1]]


# ==============================
# Echo
# ==============================
def p_echo_statement(p):
    'echo_statement : ECHO expression SEMICOLON'
    p[0] = ('echo_statement', p[2])


# ==============================
# Vacío
# ==============================
def p_empty(p):
    'empty :'
    p[0] = None


# ==============================
# Manejo de errores
# ==============================
def p_error(p):
    if p is None:
        semantic_analyzer.add_error(0, "Fin de archivo inesperado")
        return

    linea = p.lineno
    valor = p.value
    tipo = p.type
    semantic_analyzer.add_error(linea, f"Token inesperado '{valor}' (tipo: {tipo})")

    # Recuperación de errores: modo pánico
    while True:
        tok = parser.token()

        if not tok:
            semantic_analyzer.add_error(linea, "Se alcanzó fin de archivo durante recuperación de error")
            break

        if tok.type in ('SEMICOLON', 'CURLY_CLOSE'):
            parser.errok()
            return tok


# ==============================
# Utilidades de scope
# ==============================
def semantic_analyzer_push_scope(name: str = None):
    """Crea un nuevo scope"""
    semantic_analyzer.symbol_table.push_scope(name)


def semantic_analyzer_pop_scope():
    """Sale del scope actual"""
    semantic_analyzer.symbol_table.pop_scope()


# ==============================
# Compilador principal
# ==============================
parser = yacc.yacc()


def run_semantic_analysis(filename='test.php'):
    """
    Ejecuta el análisis semántico de un archivo PHP

    Args:
        filename: Ruta del archivo PHP a analizar
    """
    try:
        with open(filename, 'r') as f:
            data = f.read()

        print(f"\n{'='*70}")
        print(f"ANALISIS SEMANTICO - {filename}")
        print(f"{'='*70}\n")

        result = parser.parse(data, tracking=True)
        # Construir métodos de clases desde AST (resultado del parser)
        try:
            if result and isinstance(result, tuple) and result[0] == 'program':
                decls = result[1]
                for decl in decls:
                    if isinstance(decl, tuple) and decl[0] == 'class_declaration':
                        cname = decl[1]
                        members = decl[2]
                        for member in members:
                            if isinstance(member, tuple) and member[0] == 'function_declaration':
                                mname = member[2]
                                params = member[3] if len(member) > 3 else []
                                if cname in semantic_analyzer.classes:
                                    if mname not in semantic_analyzer.classes[cname].methods:
                                        semantic_analyzer.add_method_to_class(cname, mname, 'mixed', params)
        except Exception:
            pass

        # Post-procesar símbolos para encontrar métodos registrados con scope de clase
        for name, symbols_list in semantic_analyzer.symbol_table.symbols.items():
            for symbol in symbols_list:
                if symbol.symbol_type == 'function' and symbol.scope.startswith('class_'):
                    class_name = symbol.scope.split('_', 1)[1]
                    if class_name in semantic_analyzer.classes:
                        # Añadir método si no existe
                        if name not in semantic_analyzer.classes[class_name].methods:
                            semantic_analyzer.add_method_to_class(class_name, name, 'mixed', [])
        # Post-procesar orden lógico: detectar usos antes de definiciones y símbolos sin definir
        for name, symbols_list in semantic_analyzer.symbol_table.symbols.items():
            # recopilar definiciones y usos
            defined_entries = [s for s in symbols_list if s.defined]
            used_entries = [s for s in symbols_list if s.used]
            if used_entries:
                if defined_entries:
                    # chequear si algún uso ocurre antes de la primera definición
                    first_def_line = min((d.defined_line or d.line) for d in defined_entries)
                    for u in used_entries:
                        if u.line < first_def_line:
                            semantic_analyzer.add_warning(u.line,
                                f"Uso de '{name}' en linea {u.line} antes de su definición en linea {first_def_line} (orden lógico)")
                else:
                    # símbolo usado pero nunca definido -> error
                    for u in used_entries:
                        semantic_analyzer.add_error(u.line, f"Símbolo '{name}' usado en linea {u.line} pero nunca declarado")

        # Imprimir reporte de errores
        if semantic_analyzer.errors:
            print(f"\n[ERRORES SEMANTICOS] Se encontraron {len(semantic_analyzer.errors)} errores:")
            for error in semantic_analyzer.errors:
                print(f"  {error}")
        else:
            print("[OK] No se encontraron errores semánticos.")

        # Mostrar tabla de símbolos (SIEMPRE) — ahora muestra el nombre del test/archivo
        semantic_analyzer.print_table_of_symbols(filename)

        # Resumen final
        print(f"\n{'='*70}")
        if not semantic_analyzer.errors:
            print("RESULTADO: [OK] Analisis semantico EXITOSO")
            success = True
        else:
            print(f"RESULTADO: [X] Analisis FALLIDO - {len(semantic_analyzer.errors)} error(es)")
            success = False
        print(f"{'='*70}\n")

        return success

    except FileNotFoundError:
        print(f"ERROR: No se encontró el archivo '{filename}'")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    if len(sys.argv) > 1:
        fin = sys.argv[1]
    else:
        fin = 'test.php'

    success = run_semantic_analysis(fin)
    sys.exit(0 if success else 1)
