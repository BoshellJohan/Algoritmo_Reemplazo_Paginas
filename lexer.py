import ply.lex as lex
import sys

# lista de tokens
tokens = (
    # Reserverd words
    'ABSTRACT',
    'AND',
    'AS',
    'BREAK',
    'CALLABLE',
    'CASE',
    'CATCH',
    'CLASS',
    'CLONE',
    'CONST',
    'CONTINUE',
    'DECLARE',
    'DEFAULT',
    'DO',
    'ECHO',
    'ELSE',
    'ELSEIF',
    'ENDDECLARE',
    'ENDFOR',
    'ENDFOREACH',
    'ENDIF',
    'ENDSWITCH',
    'ENDWHILE',
    'EXTEND',
    'FINAL',
    'FINALLY',
    'FOR',
    'FOREACH',
    'FUNCTION',
    'GLOBAL',
    'GOTO',
    'IF',
    'IMPLEMENTS',
    'INCLUDE',
    'INCLUDE_ONCE',
    'INSTANCEOF',
    'INSTEADOF',
    'INTERFACE',
    'MATCH',
    'NAMESPACE',
    'NEW',
    'OR',
    'PRINT',
    'PRIVATE',
    'PROTECTED',
    'PUBLIC',
    'REQUIRE',
    'REPLACE',
    'READONLY',
    'REQUIRE_ONCE',
    'RETURN',
    'STATIC',
    'SWITCH',
    'THROW',
    'TRAIT',
    'TRY',
    'USE',
    'WHILE',
    'XOR',
    'YIELD',


    # Symbols
    'AMPERSAND',
    'AND_EQUAL',
    'BOOLEAN_AND',
    'BOOLEAN_OR',
    'DIVIDE',
    'DIV_EQUAL',
    'EQUAL',
    'ISEQUAL',
    'GREATER',
    'IS_GREATER_OR_EQUAL',
    'IS_IDENTICAL',
    'IS_NOT_EQUAL',
    'IS_NOT_IDENTICAL',
    'SMALLER',
    'IS_SMALLER_OR_EQUAL',
    'LOGICAL_AND',
    'LOGICAL_OR',
    'LOGICAL_XOR',
    'MINUS',
    'MINUS_EQUAL',
    'MINUSMINUS',
    'MOD_EQUAL',
    'MUL',
    'MUL_EQUAL',
    'PLUS',
    'PLUS_EQUAL',
    'PLUSPLUS',
    'POW',
    'POW_EQUAL',
    'SL',
    'SL_EQUAL',
    'SR',
    'SR_EQUAL',
    'XOR_EQUAL',
    'OPEN_TAG',
    'CLOSE_TAG',
    'OBJECT_OPERATOR',
    'DOUBLE_ARROW',
    'LBRACKET',
    'RBRACKET',
    'CURLY_OPEN',
    'CURLY_CLOSE',
    'CLASP_OPEN',
    'CLASP_CLOSE',
    'COMMA',
    'SEMICOLON',
    'DOT',
    'NEWLINE',
    'QUOTE',
    'OPENTAG',
    'CLOSETAG',
    'MULTI_COMMENT',
    'SINGLE_COMMENT',

    # Others
    'ID',
    'NUMBER',
    'NAME',
    'STRING',
    'BAD_VAR'
)

# Regular expressions rules for a simple tokens
t_AMPERSAND = r'&'
t_AND_EQUAL = r'&='
t_BOOLEAN_AND = r'&&'
t_BOOLEAN_OR = r'\|\|'
t_DIV_EQUAL = r'\/='
t_EQUAL = r'='
t_ISEQUAL = r'=='
t_GREATER = r'>'
t_IS_GREATER_OR_EQUAL = r'>='
t_IS_IDENTICAL = r'==='
t_IS_NOT_EQUAL = r'(!=|<>)'
t_IS_NOT_IDENTICAL = r'!=='
t_IS_SMALLER_OR_EQUAL = r'<='
t_SMALLER = r'<'
t_LOGICAL_AND = r'and'
t_LOGICAL_OR = r'or'
t_LOGICAL_XOR = r'xor'
t_MINUS = r'-'
t_MINUS_EQUAL = r'-='
t_MINUSMINUS = r'--'
t_MOD_EQUAL = r'%='
t_DIVIDE = r'\/'
t_MUL = r'\*'
t_MUL_EQUAL = r'\*='
t_PLUS = r'\+'
t_PLUSPLUS = r'\+\+'
t_PLUS_EQUAL = r'\+='
t_POW = r'\*\*'
t_POW_EQUAL = r'\*\*='
t_SL = r'<<'
t_SL_EQUAL = r'<<='
t_SR = r'>>'
t_SR_EQUAL = r'>>='
t_XOR_EQUAL = r'\^='
t_OBJECT_OPERATOR = r'->'
t_DOUBLE_ARROW = r'=>'
t_LBRACKET = r'\('
t_RBRACKET = r'\)'
t_CURLY_OPEN= r'{'
t_CURLY_CLOSE = r'}'
t_CLASP_OPEN= r'\['
t_CLASP_CLOSE = r'\]'
t_SEMICOLON = r';'
t_COMMA = r','
t_QUOTE = r'\''

def t_ABSTRACT(t):
    r'abstract'
    return t

def t_AND(t):
    r'and'
    return t

def t_AS(t):
    r'as'
    return t

def t_BREAK(t):
    r'break'
    return t

def t_CALLABLE(t):
    r'callable'
    return t

def t_CASE(t):
    r'case'
    return t

def t_CATCH(t):
    r'catch'
    return t

def t_CLASS(t):
    r'class'
    return t

def t_CLONE(t):
    r'clone'
    return t

def t_CONST(t):
    r'const'
    return t

def t_CONTINUE(t):
    r'continue'
    return t

def t_DECLARE(t):
    r'declare'
    return t

def t_DEFAULT(t):
    r'default'
    return t

def t_DO(t):
    r'do'
    return t

def t_ECHO(t):
    r'echo'
    return t

def t_ELSE(t):
    r'else'
    return t

def t_ELSEIF(t):
    r'elseif'
    return t

def t_ENDDECLARE(t):
    r'enddeclare'
    return t


def t_ENDFOR(t):
    r'endfor'
    return t

def t_ENDFOREACH(t):
    r'endforeach'
    return t

def t_ENDIF(t):
    r'endif'
    return t

def t_ENDSWITCH(t):
    r'endswitch'
    return t

def t_ENDWHILE(t):
    r'endwhile'
    return t

def t_EXTEND(t):
    r'extend'
    return t

def t_FINAL(t):
    r'final'
    return t

def t_FINALLY(t):
    r'finally'
    return t

def t_FOREACH(t):
    r'foreach'
    return t

def t_FOR(t):
    r'for'
    return t

def t_FUNCTION(t):
    r'function'
    return t

def t_GLOBAL(t):
    r'global'
    return t

def t_GOTO(t):
    r'goto'
    return t

def t_IF(t):
    r'if'
    return t

def t_IMPLEMENTS(t):
	r'implements'
	return t

def t_INCLUDE(t):
    r'include'
    return t

def t_INCLUDE_ONCE(t):
    r'include_once'
    return t

def t_INSTANCEOF(t):
    r'instanceof'
    return t

def t_INSTEADOF(t):
    r'insteadof'
    return t

def t_INTERFACE(t):
    r'interface'
    return t


def t_MATCH(t):
    r'match'
    return t

def t_NAMESPACE(t):
    r'namespace'
    return t

def t_NEW(t):
    r'new'
    return t

def t_OR(t):
    r'or'
    return t

def t_PRINT(t):
    r'print'
    return t

def t_PRIVATE(t):
    r'private'
    return t

def t_PROTECTED(t):
    r'protected'
    return t

def t_PUBLIC(t):
    r'public'
    return t

def t_REQUIRE(t):
    r'require'
    return t

def t_REPLACE(t):
    r'replace'
    return t

def t_READONLY(t):
    r'readonly'
    return t

def t_REQUIRE_ONCE(t):
    r'require_once'
    return t

def t_RETURN(t):
    r'return'
    return t

def t_STATIC(t):
    r'static'
    return t

def t_SWITCH(t):
    r'switch'
    return t

def t_THROW(t):
	r'throw'
	return t

def t_TRAIT(t):
    r'trait'
    return t

def t_TRY(t):
    r'try'
    return t

def t_USE(t):
    r'use'
    return t

def t_WHILE(t):
    r'while'
    return t

def t_XOR(t):
    r'xor'
    return t

def t_YIELD(t):
    r'yield'
    return t

def t_DOT(t):
    r'\.'
    return t

def t_OPENTAG(t):
    r'<\?php'
    return t

def t_CLOSETAG(t):
    r'\?>'
    return t

def t_NEWLINE(t):
    r'(\n+)'
    t.lexer.lineno += len(t.value)

t_ignore = ' \t'

def t_MULTI_COMMENT(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')

def t_SINGLE_COMMENT(t):
    r'//(.)*?\n'
    t.lexer.lineno += 1

def t_BAD_VAR(t):
    r'\$[0-9]\w*'
    raise ValueError(f"Lexical error: invalid variable name '{t.value}'")

def t_NUMBER(t):
    r'\d+(\.\d+)?(?=[^a-zA-Z0-9$]|$)'
    t.value = float(t.value)
    return t

def t_STRING(t):
    r'(\"([^\\\n]|(\\.))*?\")|(\'([^\\\n]|(\\.))*?\')'
    # Elimina las comillas externas
    t.value = t.value[1:-1]
    return t

def t_NAME(t):
    r'[a-zA-Z_]\w*'
    return t

def t_ID(t):
    r'\$[a-zA-Z_]\w*'
    return t

def t_error(t):
    raise ValueError("Lexical error: Unrecognized token '" + t.value[0] + "'")


def test(data, lexer):
    lexer.input(data)
    while True:
        tok = lexer.token()
        if not tok:
            break
        print(tok)


lexer = lex.lex()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        fin = sys.argv[1]
    else:
        fin = 'test.php'

    with open(fin, 'r') as f:
        data = f.read()

    print(data)

    try:
        lexer.input(data)
        test(data, lexer)
    except ValueError as e:
        print(e)
        print("Analysis stopped due to lexical error.")