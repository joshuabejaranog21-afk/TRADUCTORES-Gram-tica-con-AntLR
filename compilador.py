"""
compilador.py  -  Analizador Léxico / Sintáctico / Código Intermedio / Intérprete
Lenguaje: PseudoC (subconjunto de C)
Autor:    <nombre del alumno>
Versión:  Python 3.x
"""

import sys
import os

# ══════════════════════════════════════════════════════════════════════════════
#  TOKENS
# ══════════════════════════════════════════════════════════════════════════════

# Palabras reservadas
TK_PROGRAM  = 'PROGRAM'
TK_CHAR     = 'CHAR'
TK_INT      = 'INT'
TK_FLOAT    = 'FLOAT'
TK_IF       = 'IF'
TK_ELSE     = 'ELSE'
TK_FOR      = 'FOR'
TK_WHILE    = 'WHILE'
TK_DO       = 'DO'
TK_RETURN   = 'RETURN'
TK_SWITCH   = 'SWITCH'
TK_CASE     = 'CASE'
TK_DEFAULT  = 'DEFAULT'
TK_PRINT    = 'PRINT'   # printf / print
TK_INPUT    = 'INPUT'   # scanf  / input

# Literales
TK_ID         = 'ID'
TK_INT_CONST  = 'INT_CONST'
TK_HEX_CONST  = 'HEX_CONST'
TK_REAL_CONST = 'REAL_CONST'
TK_STRING     = 'STRING'

# Operadores aritméticos
TK_PLUS   = 'PLUS'
TK_MINUS  = 'MINUS'
TK_TIMES  = 'TIMES'
TK_DIVIDE = 'DIVIDE'
TK_MOD    = 'MOD'

# Operadores relacionales / lógicos
TK_EQ  = 'EQ'    # ==
TK_NEQ = 'NEQ'   # !=
TK_LT  = 'LT'    # <
TK_LE  = 'LE'    # <=
TK_GE  = 'GE'    # >=
TK_GT  = 'GT'    # >
TK_OR  = 'OR'    # ||
TK_AND = 'AND'   # &&
TK_NOT = 'NOT'   # !

# Asignación y delimitadores
TK_ASSIGN    = 'ASSIGN'
TK_LPAREN    = 'LPAREN'
TK_RPAREN    = 'RPAREN'
TK_LBRACKET  = 'LBRACKET'
TK_RBRACKET  = 'RBRACKET'
TK_LBRACE    = 'LBRACE'
TK_RBRACE    = 'RBRACE'
TK_SEMICOLON = 'SEMICOLON'
TK_COMMA     = 'COMMA'
TK_COLON     = 'COLON'

TK_EOF = 'EOF'

# Códigos internos para cada token
TOKEN_CODE = {
    TK_PROGRAM: 1,  TK_CHAR: 2,    TK_INT: 3,      TK_FLOAT: 4,
    TK_IF: 5,       TK_ELSE: 6,    TK_FOR: 7,       TK_WHILE: 8,
    TK_DO: 9,       TK_RETURN: 10, TK_SWITCH: 11,   TK_CASE: 12,
    TK_DEFAULT: 13, TK_PRINT: 14,  TK_INPUT: 15,
    TK_ID: 20,
    TK_INT_CONST: 30,  TK_HEX_CONST: 31,
    TK_REAL_CONST: 32, TK_STRING: 33,
    TK_PLUS: 40,  TK_MINUS: 41, TK_TIMES: 42, TK_DIVIDE: 43, TK_MOD: 44,
    TK_EQ: 50,    TK_NEQ: 51,   TK_LT: 52,    TK_LE: 53,
    TK_GE: 54,    TK_GT: 55,    TK_OR: 60,    TK_AND: 61,    TK_NOT: 62,
    TK_ASSIGN: 70,
    TK_LPAREN: 80,   TK_RPAREN: 81,   TK_LBRACKET: 82, TK_RBRACKET: 83,
    TK_LBRACE: 84,   TK_RBRACE: 85,   TK_SEMICOLON: 86,
    TK_COMMA: 87,    TK_COLON: 88,
    TK_EOF: 99,
}

RESERVED = {
    'char': TK_CHAR,   'int': TK_INT,    'float': TK_FLOAT,
    'if': TK_IF,       'else': TK_ELSE,  'for': TK_FOR,
    'while': TK_WHILE, 'do': TK_DO,      'return': TK_RETURN,
    'switch': TK_SWITCH,'case': TK_CASE, 'default': TK_DEFAULT,
    'program': TK_PROGRAM,
    'printf': TK_PRINT, 'print': TK_PRINT,
    'scanf':  TK_INPUT, 'input': TK_INPUT,
}


class Token:
    def __init__(self, type_, value, line):
        self.type  = type_
        self.value = value
        self.line  = line
        self.code  = TOKEN_CODE.get(type_, 0)

    def __repr__(self):
        return f'Token({self.type}, {self.value!r}, L{self.line})'


# ══════════════════════════════════════════════════════════════════════════════
#  ANALIZADOR LÉXICO
# ══════════════════════════════════════════════════════════════════════════════

class LexerError(Exception):
    def __init__(self, msg, line, char):
        super().__init__(msg)
        self.line = line
        self.char = char


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.tokens : list[Token] = []
        self.errors : list[LexerError] = []

    # ── helpers ─────────────────────────────────────────────────────────────

    def _ch(self) -> str | None:
        return self.source[self.pos] if self.pos < len(self.source) else None

    def _peek(self, n=1) -> str | None:
        p = self.pos + n
        return self.source[p] if p < len(self.source) else None

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
        return ch

    # ── skippers ────────────────────────────────────────────────────────────

    def _skip_ws(self):
        while self._ch() and self._ch() in ' \t\r\n':
            self._advance()

    def _skip_block_comment(self):
        depth = 1
        while self.pos < len(self.source) and depth > 0:
            if self._ch() == '/' and self._peek() == '*':
                self._advance(); self._advance()
                depth += 1
            elif self._ch() == '*' and self._peek() == '/':
                self._advance(); self._advance()
                depth -= 1
            else:
                self._advance()
        if depth > 0:
            raise LexerError("Comentario /* sin cerrar", self.line, '/*')

    def _skip_line_comment(self):
        while self._ch() and self._ch() != '\n':
            self._advance()

    # ── readers ─────────────────────────────────────────────────────────────

    def _read_identifier(self) -> Token:
        start = self.pos
        line  = self.line
        while self._ch() and (self._ch().isalnum() or self._ch() == '_'):
            self._advance()
        lexeme = self.source[start:self.pos][:80]          # longitud máx. 80
        tok_type = RESERVED.get(lexeme, TK_ID)
        return Token(tok_type, lexeme, line)

    def _read_number(self) -> Token:
        line  = self.line
        start = self.pos

        # Hexadecimal: 0x…
        if self._ch() == '0' and self._peek() in ('x', 'X'):
            self._advance(); self._advance()
            hex_start = self.pos
            while self._ch() and self._ch() in '0123456789abcdefABCDEF':
                self._advance()
            if self.pos == hex_start:
                raise LexerError("Constante hexadecimal inválida", line, '0x')
            return Token(TK_HEX_CONST, self.source[start:self.pos], line)

        # Parte entera
        while self._ch() and self._ch().isdigit():
            self._advance()

        is_real = False

        # Parte fraccionaria  .dígitos
        if self._ch() == '.' and self._peek() and self._peek().isdigit():
            is_real = True
            self._advance()
            while self._ch() and self._ch().isdigit():
                self._advance()

        # Exponente  E(+|-)dígitos
        if self._ch() in ('E', 'e'):
            is_real = True
            self._advance()
            if self._ch() in ('+', '-'):
                self._advance()
            if not (self._ch() and self._ch().isdigit()):
                raise LexerError("Exponente inválido en constante real", line, 'E')
            while self._ch() and self._ch().isdigit():
                self._advance()

        lexeme = self.source[start:self.pos]
        return Token(TK_REAL_CONST if is_real else TK_INT_CONST, lexeme, line)

    def _read_string(self) -> Token:
        line = self.line
        self._advance()          # comilla de apertura
        start = self.pos
        while self._ch() and self._ch() != '"' and self._ch() != '\n':
            self._advance()
        if self._ch() != '"':
            raise LexerError("Cadena sin cerrar", line, '"')
        lexeme = self.source[start:self.pos]
        self._advance()          # comilla de cierre
        return Token(TK_STRING, lexeme, line)

    # ── main tokenize ────────────────────────────────────────────────────────

    def tokenize(self) -> list[Token]:
        while self.pos < len(self.source):
            self._skip_ws()
            if self.pos >= len(self.source):
                break

            ch   = self._ch()
            line = self.line

            # Comentarios
            if ch == '/' and self._peek() == '*':
                self._advance(); self._advance()
                try:
                    self._skip_block_comment()
                except LexerError as e:
                    self.errors.append(e)
                continue

            if ch == '/' and self._peek() == '/':
                self._advance(); self._advance()
                self._skip_line_comment()
                continue

            # Identificadores / palabras reservadas
            if ch.isalpha() or ch == '_':
                self.tokens.append(self._read_identifier())
                continue

            # Números
            if ch.isdigit():
                try:
                    self.tokens.append(self._read_number())
                except LexerError as e:
                    self.errors.append(e)
                    self._advance()
                continue

            # Cadenas
            if ch == '"':
                try:
                    self.tokens.append(self._read_string())
                except LexerError as e:
                    self.errors.append(e)
                    self._advance()
                continue

            # Operadores y delimitadores — consumir el carácter primero
            self._advance()

            if ch == '=':
                if self._ch() == '=': self._advance(); self.tokens.append(Token(TK_EQ,     '==', line))
                else:                                  self.tokens.append(Token(TK_ASSIGN,  '=',  line))
            elif ch == '!':
                if self._ch() == '=': self._advance(); self.tokens.append(Token(TK_NEQ,    '!=', line))
                else:                                  self.tokens.append(Token(TK_NOT,     '!',  line))
            elif ch == '<':
                if self._ch() == '=': self._advance(); self.tokens.append(Token(TK_LE,     '<=', line))
                else:                                  self.tokens.append(Token(TK_LT,      '<',  line))
            elif ch == '>':
                if self._ch() == '=': self._advance(); self.tokens.append(Token(TK_GE,     '>=', line))
                else:                                  self.tokens.append(Token(TK_GT,      '>',  line))
            elif ch == '|':
                if self._ch() == '|': self._advance(); self.tokens.append(Token(TK_OR,     '||', line))
                else: self.errors.append(LexerError(f"Carácter inesperado '{ch}'", line, ch))
            elif ch == '&':
                if self._ch() == '&': self._advance(); self.tokens.append(Token(TK_AND,    '&&', line))
                else: self.errors.append(LexerError(f"Carácter inesperado '{ch}'", line, ch))
            elif ch == '+':  self.tokens.append(Token(TK_PLUS,     '+', line))
            elif ch == '-':  self.tokens.append(Token(TK_MINUS,    '-', line))
            elif ch == '*':  self.tokens.append(Token(TK_TIMES,    '*', line))
            elif ch == '/':  self.tokens.append(Token(TK_DIVIDE,   '/', line))
            elif ch == '%':  self.tokens.append(Token(TK_MOD,      '%', line))
            elif ch == '(':  self.tokens.append(Token(TK_LPAREN,   '(', line))
            elif ch == ')':  self.tokens.append(Token(TK_RPAREN,   ')', line))
            elif ch == '[':  self.tokens.append(Token(TK_LBRACKET, '[', line))
            elif ch == ']':  self.tokens.append(Token(TK_RBRACKET, ']', line))
            elif ch == '{':  self.tokens.append(Token(TK_LBRACE,   '{', line))
            elif ch == '}':  self.tokens.append(Token(TK_RBRACE,   '}', line))
            elif ch == ';':  self.tokens.append(Token(TK_SEMICOLON,';', line))
            elif ch == ',':  self.tokens.append(Token(TK_COMMA,    ',', line))
            elif ch == ':':  self.tokens.append(Token(TK_COLON,    ':', line))
            else:
                self.errors.append(LexerError(f"Carácter inesperado '{ch}'", line, ch))

        self.tokens.append(Token(TK_EOF, 'EOF', self.line))
        return self.tokens


# ══════════════════════════════════════════════════════════════════════════════
#  NODOS DEL AST
# ══════════════════════════════════════════════════════════════════════════════

class ProgramNode:
    def __init__(self, name, block):       self.name = name;  self.block = block

class BlockNode:
    def __init__(self, stmts):             self.stmts = stmts

class DeclVarNode:
    def __init__(self, tipo, vars_):       self.tipo = tipo;  self.vars = vars_   # [(name, size|None)]

class AssignNode:
    def __init__(self, var, idx, expr):    self.var = var;    self.idx = idx;     self.expr = expr

class ReturnNode:
    def __init__(self, expr):              self.expr = expr

class IfNode:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_

class WhileNode:
    def __init__(self, cond, body):        self.cond = cond;  self.body = body

class DoWhileNode:
    def __init__(self, body, cond):        self.body = body;  self.cond = cond

class ForNode:
    def __init__(self, iv, ie, cond, uv, ue, body):
        self.iv = iv; self.ie = ie; self.cond = cond
        self.uv = uv; self.ue = ue; self.body = body

class SwitchNode:
    def __init__(self, expr, cases, default_stmts):
        self.expr = expr; self.cases = cases; self.default_stmts = default_stmts

class PrintNode:
    def __init__(self, args):              self.args = args

class InputNode:
    def __init__(self, vars_):             self.vars = vars_   # [(name, idx|None)]

class BinOpNode:
    def __init__(self, op, left, right):   self.op = op; self.left = left; self.right = right

class UnOpNode:
    def __init__(self, op, operand):       self.op = op; self.operand = operand

class VarNode:
    def __init__(self, name, idx=None):    self.name = name;  self.idx = idx

class ConstNode:
    def __init__(self, kind, value):       self.kind = kind;  self.value = value
    # kind: 'int' | 'real' | 'string'


# ══════════════════════════════════════════════════════════════════════════════
#  ANALIZADOR SINTÁCTICO  (descenso recursivo)
# ══════════════════════════════════════════════════════════════════════════════

class ParseError(Exception):
    def __init__(self, msg, line):
        super().__init__(msg); self.line = line


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos    = 0

    def _cur(self)          -> Token: return self.tokens[self.pos]
    def _peek(self, n=1)    -> Token:
        p = self.pos + n
        return self.tokens[p] if p < len(self.tokens) else self.tokens[-1]

    def _advance(self)      -> Token:
        tok = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def _expect(self, type_) -> Token:
        tok = self._cur()
        if tok.type != type_:
            raise ParseError(
                f"Se esperaba {type_}, se encontró {tok.type} ('{tok.value}')", tok.line)
        return self._advance()

    def _match(self, *types) -> Token | None:
        if self._cur().type in types:
            return self._advance()
        return None

    # ── programa ─────────────────────────────────────────────────────────────

    def parse(self):
        node = self._parse_program()
        self._expect(TK_EOF)
        return node

    def _parse_program(self):
        self._expect(TK_PROGRAM)
        name = self._expect(TK_ID).value
        block = self._parse_block()
        return ProgramNode(name, block)

    # ── bloque ────────────────────────────────────────────────────────────────

    def _parse_block(self):
        self._expect(TK_LBRACE)
        stmts = []
        while self._cur().type not in (TK_RBRACE, TK_EOF):
            s = self._parse_orden()
            if s is not None:
                stmts.append(s)
        self._expect(TK_RBRACE)
        return BlockNode(stmts)

    # ── orden (instrucción) ───────────────────────────────────────────────────

    def _parse_orden(self):
        t = self._cur()

        if t.type in (TK_INT, TK_CHAR, TK_FLOAT):
            return self._parse_decl()
        if t.type == TK_INPUT:
            return self._parse_input()
        if t.type == TK_PRINT:
            return self._parse_print()
        if t.type == TK_LBRACE:
            return self._parse_block()
        if t.type == TK_IF:
            return self._parse_if()
        if t.type == TK_DO:
            return self._parse_do_while()
        if t.type == TK_WHILE:
            return self._parse_while()
        if t.type == TK_FOR:
            return self._parse_for()
        if t.type == TK_SWITCH:
            return self._parse_switch()
        if t.type == TK_RETURN:
            self._advance()
            expr = None
            if self._cur().type != TK_SEMICOLON:
                expr = self._parse_expr()
            self._expect(TK_SEMICOLON)
            return ReturnNode(expr)
        if t.type == TK_ID:
            return self._parse_assign()

        # token inesperado — recuperar avanzando
        self._advance()
        return None

    # ── declaración de variables ──────────────────────────────────────────────
    #  TIPO id ([CONS])? (, id ([CONS])?)* ;

    def _parse_decl(self):
        tipo = self._advance().value    # int / char / float
        vars_ = []

        def read_one():
            name = self._expect(TK_ID).value
            size = None
            if self._match(TK_LBRACKET):
                tok = self._cur()
                if tok.type == TK_INT_CONST:
                    size = int(self._advance().value)
                self._expect(TK_RBRACKET)
            vars_.append((name, size))

        read_one()
        while self._match(TK_COMMA):
            read_one()
        self._expect(TK_SEMICOLON)
        return DeclVarNode(tipo, vars_)

    # ── asignación  variable = E ; ────────────────────────────────────────────

    def _parse_assign(self):
        name = self._advance().value
        idx  = None
        if self._match(TK_LBRACKET):
            idx = self._parse_expr()
            self._expect(TK_RBRACKET)
        if self._match(TK_ASSIGN):
            expr = self._parse_expr()
            self._expect(TK_SEMICOLON)
            return AssignNode(name, idx, expr)
        # expresión-sentencia (llamada a función, etc.)
        self._expect(TK_SEMICOLON)
        return VarNode(name, idx)

    # ── print ( E (, E)* ) ; ─────────────────────────────────────────────────

    def _parse_print(self):
        self._advance()
        self._expect(TK_LPAREN)
        args = [self._parse_expr()]
        while self._match(TK_COMMA):
            args.append(self._parse_expr())
        self._expect(TK_RPAREN)
        self._expect(TK_SEMICOLON)
        return PrintNode(args)

    # ── input ( variable (, variable)* ) ; ───────────────────────────────────

    def _parse_input(self):
        self._advance()
        self._expect(TK_LPAREN)
        vars_ = []

        def read_var():
            name = self._expect(TK_ID).value
            idx  = None
            if self._match(TK_LBRACKET):
                idx = self._parse_expr()
                self._expect(TK_RBRACKET)
            vars_.append((name, idx))

        read_var()
        while self._match(TK_COMMA):
            read_var()
        self._expect(TK_RPAREN)
        self._expect(TK_SEMICOLON)
        return InputNode(vars_)

    # ── if ───────────────────────────────────────────────────────────────────

    def _parse_if(self):
        self._advance()
        self._expect(TK_LPAREN)
        cond = self._parse_expr()
        self._expect(TK_RPAREN)
        then_ = self._parse_orden()
        else_ = None
        if self._match(TK_ELSE):
            else_ = self._parse_orden()
        return IfNode(cond, then_, else_)

    # ── while ─────────────────────────────────────────────────────────────────

    def _parse_while(self):
        self._advance()
        self._expect(TK_LPAREN)
        cond = self._parse_expr()
        self._expect(TK_RPAREN)
        body = self._parse_orden()
        return WhileNode(cond, body)

    # ── do … while ────────────────────────────────────────────────────────────

    def _parse_do_while(self):
        self._advance()
        body = self._parse_orden()
        self._expect(TK_WHILE)
        self._expect(TK_LPAREN)
        cond = self._parse_expr()
        self._expect(TK_RPAREN)
        self._expect(TK_SEMICOLON)
        return DoWhileNode(body, cond)

    # ── for ───────────────────────────────────────────────────────────────────

    def _parse_for(self):
        self._advance()
        self._expect(TK_LPAREN)
        iv = self._expect(TK_ID).value
        self._expect(TK_ASSIGN)
        ie = self._parse_expr()
        self._expect(TK_SEMICOLON)
        cond = self._parse_expr()
        self._expect(TK_SEMICOLON)
        uv = self._expect(TK_ID).value
        self._expect(TK_ASSIGN)
        ue = self._parse_expr()
        self._expect(TK_RPAREN)
        body = self._parse_orden()
        return ForNode(iv, ie, cond, uv, ue, body)

    # ── switch ────────────────────────────────────────────────────────────────

    def _parse_switch(self):
        self._advance()
        self._expect(TK_LPAREN)
        expr = self._parse_expr()
        self._expect(TK_RPAREN)
        self._expect(TK_LBRACE)
        cases        = []
        default_stmts = None

        while self._cur().type not in (TK_RBRACE, TK_EOF):
            if self._cur().type == TK_CASE:
                self._advance()
                val = self._parse_expr()
                self._expect(TK_COLON)
                stmts = []
                while self._cur().type not in (TK_CASE, TK_DEFAULT, TK_RBRACE, TK_EOF):
                    s = self._parse_orden()
                    if s: stmts.append(s)
                cases.append((val, stmts))
            elif self._cur().type == TK_DEFAULT:
                self._advance()
                self._expect(TK_COLON)
                default_stmts = []
                while self._cur().type not in (TK_CASE, TK_RBRACE, TK_EOF):
                    s = self._parse_orden()
                    if s: default_stmts.append(s)
            else:
                self._advance()

        self._expect(TK_RBRACE)
        return SwitchNode(expr, cases, default_stmts)

    # ── expresiones (precedencia ascendente) ──────────────────────────────────
    #
    #  E  → e1 (|| e1)*
    #  e1 → e2 (&& e2)*
    #  e2 → ! e3 | e3
    #  e3 → e4 (relop e4)?
    #  e4 → e5 ((+|-) e5)*
    #  e5 → e6 ((*|/|%) e6)*
    #  e6 → (+|-) OP | OP
    #  OP → id[E] | CONS | (E)

    def _parse_expr(self):
        left = self._parse_e1()
        while self._cur().type == TK_OR:
            op = self._advance().value
            left = BinOpNode(op, left, self._parse_e1())
        return left

    def _parse_e1(self):
        left = self._parse_e2()
        while self._cur().type == TK_AND:
            op = self._advance().value
            left = BinOpNode(op, left, self._parse_e2())
        return left

    def _parse_e2(self):
        if self._cur().type == TK_NOT:
            op = self._advance().value
            return UnOpNode(op, self._parse_e3())
        return self._parse_e3()

    def _parse_e3(self):
        left = self._parse_e4()
        if self._cur().type in (TK_EQ, TK_NEQ, TK_LT, TK_LE, TK_GE, TK_GT):
            op = self._advance().value
            left = BinOpNode(op, left, self._parse_e4())
        return left

    def _parse_e4(self):
        left = self._parse_e5()
        while self._cur().type in (TK_PLUS, TK_MINUS):
            op = self._advance().value
            left = BinOpNode(op, left, self._parse_e5())
        return left

    def _parse_e5(self):
        left = self._parse_e6()
        while self._cur().type in (TK_TIMES, TK_DIVIDE, TK_MOD):
            op = self._advance().value
            left = BinOpNode(op, left, self._parse_e6())
        return left

    def _parse_e6(self):
        if self._cur().type in (TK_PLUS, TK_MINUS):
            op = self._advance().value
            return UnOpNode(op, self._parse_op())
        return self._parse_op()

    def _parse_op(self):
        tok = self._cur()

        if tok.type == TK_ID:
            name = self._advance().value
            if self._match(TK_LBRACKET):
                idx = self._parse_expr()
                self._expect(TK_RBRACKET)
                return VarNode(name, idx)
            return VarNode(name)

        if tok.type == TK_INT_CONST:
            self._advance()
            return ConstNode('int', int(tok.value))

        if tok.type == TK_HEX_CONST:
            self._advance()
            return ConstNode('int', int(tok.value, 16))

        if tok.type == TK_REAL_CONST:
            self._advance()
            return ConstNode('real', float(tok.value))

        if tok.type == TK_STRING:
            self._advance()
            return ConstNode('string', tok.value)

        if tok.type == TK_LPAREN:
            self._advance()
            expr = self._parse_expr()
            self._expect(TK_RPAREN)
            return expr

        raise ParseError(
            f"Token inesperado en expresión: {tok.type} ('{tok.value}')", tok.line)


# ══════════════════════════════════════════════════════════════════════════════
#  GENERADOR DE CÓDIGO INTERMEDIO  (cuádruplos)
# ══════════════════════════════════════════════════════════════════════════════

class Quad:
    def __init__(self, op, a1, a2, res):
        self.op  = op
        self.a1  = a1
        self.a2  = a2
        self.res = res

    def __str__(self):
        return f"({self.op:<10} {str(self.a1):<14} {str(self.a2):<10} {self.res})"


class CodeGen:
    def __init__(self):
        self.quads   : list[Quad] = []
        self._temps  = 0
        self._labels = 0

    def _new_temp(self):
        self._temps += 1
        return f"t{self._temps}"

    def _new_label(self):
        self._labels += 1
        return f"L{self._labels}"

    def _emit(self, op, a1='-', a2='-', res='-') -> Quad:
        q = Quad(op, a1, a2, res)
        self.quads.append(q)
        return q

    def _label(self, lbl):
        self._emit('LABEL', lbl)

    # ── entry point ──────────────────────────────────────────────────────────

    def generate(self, node):
        self._gen(node)

    def _gen(self, node):
        if   isinstance(node, ProgramNode): self._gen_program(node)
        elif isinstance(node, BlockNode):   self._gen_block(node)
        elif isinstance(node, DeclVarNode): self._gen_decl(node)
        elif isinstance(node, AssignNode):  self._gen_assign(node)
        elif isinstance(node, IfNode):      self._gen_if(node)
        elif isinstance(node, WhileNode):   self._gen_while(node)
        elif isinstance(node, DoWhileNode): self._gen_do(node)
        elif isinstance(node, ForNode):     self._gen_for(node)
        elif isinstance(node, SwitchNode):  self._gen_switch(node)
        elif isinstance(node, PrintNode):   self._gen_print(node)
        elif isinstance(node, InputNode):   self._gen_input(node)
        elif isinstance(node, ReturnNode):  self._gen_return(node)

    def _gen_program(self, n: ProgramNode):
        self._emit('PROG', n.name)
        self._gen_block(n.block)
        self._emit('END')

    def _gen_block(self, n: BlockNode):
        for s in n.stmts: self._gen(s)

    def _gen_decl(self, n: DeclVarNode):
        for name, size in n.vars:
            if size is not None:
                self._emit('DECL_ARR', n.tipo, size, name)
            else:
                self._emit('DECL', n.tipo, '-', name)

    def _gen_assign(self, n: AssignNode):
        val = self._eval(n.expr)
        if n.idx is not None:
            idx = self._eval(n.idx)
            self._emit('ASGN_IDX', val, idx, n.var)
        else:
            self._emit('ASGN', val, '-', n.var)

    _RELOP = {'==':'EQ','!=':'NEQ','<':'LT','<=':'LE','>':'GT','>=':'GE'}
    _AROP  = {'+':'ADD','-':'SUB','*':'MUL','/':'DIV','%':'MOD'}
    _LOGOP = {'||':'OR','&&':'AND'}

    def _eval(self, node) -> str:
        if isinstance(node, ConstNode):
            return repr(node.value) if node.kind == 'string' else str(node.value)

        if isinstance(node, VarNode):
            if node.idx is not None:
                idx = self._eval(node.idx)
                t   = self._new_temp()
                self._emit('IDX', node.name, idx, t)
                return t
            return node.name

        if isinstance(node, BinOpNode):
            l  = self._eval(node.left)
            r  = self._eval(node.right)
            t  = self._new_temp()
            op = (self._RELOP.get(node.op)
                  or self._AROP.get(node.op)
                  or self._LOGOP.get(node.op)
                  or node.op)
            self._emit(op, l, r, t)
            return t

        if isinstance(node, UnOpNode):
            val = self._eval(node.operand)
            t   = self._new_temp()
            if node.op == '-':  self._emit('NEG', val, '-', t)
            elif node.op == '!': self._emit('NOT', val, '-', t)
            else:               self._emit('POS', val, '-', t)
            return t

        return '-'

    def _gen_if(self, n: IfNode):
        cond        = self._eval(n.cond)
        false_lbl   = self._new_label()
        end_lbl     = self._new_label()
        self._emit('JMPF', cond, '-', false_lbl)
        self._gen(n.then_)
        if n.else_:
            self._emit('JMP', '-', '-', end_lbl)
        self._label(false_lbl)
        if n.else_:
            self._gen(n.else_)
            self._label(end_lbl)

    def _gen_while(self, n: WhileNode):
        start = self._new_label();  end = self._new_label()
        self._label(start)
        cond = self._eval(n.cond)
        self._emit('JMPF', cond, '-', end)
        self._gen(n.body)
        self._emit('JMP', '-', '-', start)
        self._label(end)

    def _gen_do(self, n: DoWhileNode):
        start = self._new_label()
        self._label(start)
        self._gen(n.body)
        cond = self._eval(n.cond)
        self._emit('JMPT', cond, '-', start)

    def _gen_for(self, n: ForNode):
        iv = self._eval(n.ie)
        self._emit('ASGN', iv, '-', n.iv)
        start = self._new_label();  end = self._new_label()
        self._label(start)
        cond = self._eval(n.cond)
        self._emit('JMPF', cond, '-', end)
        self._gen(n.body)
        uv = self._eval(n.ue)
        self._emit('ASGN', uv, '-', n.uv)
        self._emit('JMP', '-', '-', start)
        self._label(end)

    def _gen_switch(self, n: SwitchNode):
        ev  = self._eval(n.expr)
        end = self._new_label()
        lbls = []
        for cv, _ in n.cases:
            lbl = self._new_label()
            lbls.append(lbl)
            cv2 = self._eval(cv)
            t   = self._new_temp()
            self._emit('EQ', ev, cv2, t)
            self._emit('JMPT', t, '-', lbl)
        def_lbl = self._new_label() if n.default_stmts else end
        self._emit('JMP', '-', '-', def_lbl)
        for i, (_, stmts) in enumerate(n.cases):
            self._label(lbls[i])
            for s in stmts: self._gen(s)
            self._emit('JMP', '-', '-', end)
        if n.default_stmts:
            self._label(def_lbl)
            for s in n.default_stmts: self._gen(s)
        self._label(end)

    def _gen_print(self, n: PrintNode):
        for a in n.args:
            val = self._eval(a)
            self._emit('PRINT', val)

    def _gen_input(self, n: InputNode):
        for name, idx in n.vars:
            if idx is not None:
                i = self._eval(idx)
                self._emit('INPUT_IDX', name, i)
            else:
                self._emit('INPUT', name)

    def _gen_return(self, n: ReturnNode):
        if n.expr:
            val = self._eval(n.expr)
            self._emit('RET', val)
        else:
            self._emit('RET')


# ══════════════════════════════════════════════════════════════════════════════
#  INTÉRPRETE  (ejecución directa del AST)
# ══════════════════════════════════════════════════════════════════════════════

class _Return(Exception):
    def __init__(self, v): self.v = v


class Interpreter:
    def __init__(self):
        self.env : dict = {}

    def run(self, node):
        try:
            self._exec(node)
        except _Return:
            pass

    def _exec(self, node):
        if isinstance(node, ProgramNode):
            self._exec(node.block)
        elif isinstance(node, BlockNode):
            for s in node.stmts: self._exec(s)
        elif isinstance(node, DeclVarNode):
            for name, size in node.vars:
                if size is not None:
                    self.env[name] = [0] * size
                else:
                    self.env[name] = 0.0 if node.tipo == 'float' else 0
        elif isinstance(node, AssignNode):
            val = self._eval(node.expr)
            if node.idx is not None:
                i = int(self._eval(node.idx))
                self.env[node.var][i] = val
            else:
                self.env[node.var] = val
        elif isinstance(node, IfNode):
            if self._eval(node.cond):
                self._exec(node.then_)
            elif node.else_:
                self._exec(node.else_)
        elif isinstance(node, WhileNode):
            while self._eval(node.cond):
                self._exec(node.body)
        elif isinstance(node, DoWhileNode):
            self._exec(node.body)
            while self._eval(node.cond):
                self._exec(node.body)
        elif isinstance(node, ForNode):
            self.env[node.iv] = self._eval(node.ie)
            while self._eval(node.cond):
                self._exec(node.body)
                self.env[node.uv] = self._eval(node.ue)
        elif isinstance(node, SwitchNode):
            val     = self._eval(node.expr)
            matched = False
            for cv, stmts in node.cases:
                if not matched and self._eval(cv) == val:
                    matched = True
                if matched:
                    for s in stmts: self._exec(s)
            if not matched and node.default_stmts:
                for s in node.default_stmts: self._exec(s)
        elif isinstance(node, PrintNode):
            parts = []
            for a in node.args:
                v = self._eval(a)
                parts.append(str(v))
            print(''.join(parts))
        elif isinstance(node, InputNode):
            for name, idx in node.vars:
                raw = input(f"  {name}: ")
                try:
                    val = float(raw) if '.' in raw else int(raw)
                except ValueError:
                    val = raw
                if idx is not None:
                    i = int(self._eval(idx))
                    self.env[name][i] = val
                else:
                    self.env[name] = val
        elif isinstance(node, ReturnNode):
            raise _Return(self._eval(node.expr) if node.expr else None)

    def _eval(self, node):
        if isinstance(node, ConstNode):
            return node.value
        if isinstance(node, VarNode):
            val = self.env.get(node.name, 0)
            if node.idx is not None:
                return val[int(self._eval(node.idx))]
            return val
        if isinstance(node, BinOpNode):
            l, r = self._eval(node.left), self._eval(node.right)
            op   = node.op
            if op == '+':  return l + r
            if op == '-':  return l - r
            if op == '*':  return l * r
            if op == '/':
                if r == 0: raise ZeroDivisionError("División por cero")
                return l / r if isinstance(l, float) or isinstance(r, float) else l // r
            if op == '%':  return l % r
            if op == '==': return int(l == r)
            if op == '!=': return int(l != r)
            if op == '<':  return int(l <  r)
            if op == '<=': return int(l <= r)
            if op == '>':  return int(l >  r)
            if op == '>=': return int(l >= r)
            if op == '||': return int(bool(l) or  bool(r))
            if op == '&&': return int(bool(l) and bool(r))
        if isinstance(node, UnOpNode):
            v = self._eval(node.operand)
            if node.op == '-': return -v
            if node.op == '!': return int(not v)
            return v
        return 0


# ══════════════════════════════════════════════════════════════════════════════
#  TABLA DE SÍMBOLOS
# ══════════════════════════════════════════════════════════════════════════════

class Symbol:
    def __init__(self, name, tipo, is_array=False, size=None, line=0):
        self.name     = name
        self.tipo     = tipo        # 'int' | 'float' | 'char'
        self.is_array = is_array
        self.size     = size
        self.line     = line


class SymbolTable:
    def __init__(self):
        self.table : dict[str, Symbol] = {}

    def declare(self, name, tipo, is_array=False, size=None, line=0):
        self.table[name] = Symbol(name, tipo, is_array, size, line)

    def lookup(self, name) -> Symbol | None:
        return self.table.get(name)

    def all_symbols(self):
        return list(self.table.values())


# ══════════════════════════════════════════════════════════════════════════════
#  ANALIZADOR SEMÁNTICO
# ══════════════════════════════════════════════════════════════════════════════

# Tabla de tipos para operaciones binarias
#  clave: (tipo_izq, tipo_der) → tipo_resultado
_TBL_ARITH = {          # + - * /
    ('int',   'int'):   'int',
    ('float', 'float'): 'float',
    ('int',   'float'): 'float',
    ('float', 'int'):   'float',
    ('char',  'int'):   'int',
    ('int',   'char'):  'int',
    ('char',  'char'):  'int',
}
_TBL_MOD = {            # %  solo enteros
    ('int',  'int'):    'int',
    ('char', 'int'):    'int',
    ('int',  'char'):   'int',
}
_TBL_RELOP = {          # == != < <= > >=  → siempre int (booleano)
    ('int',   'int'):   'int',
    ('float', 'float'): 'int',
    ('int',   'float'): 'int',
    ('float', 'int'):   'int',
    ('char',  'char'):  'int',
    ('char',  'int'):   'int',
    ('int',   'char'):  'int',
}
_TBL_LOGOP = {          # || &&
    ('int',   'int'):   'int',
    ('float', 'float'): 'int',
    ('int',   'float'): 'int',
    ('float', 'int'):   'int',
    ('char',  'int'):   'int',
    ('int',   'char'):  'int',
}

TYPE_TABLES = {
    '+': _TBL_ARITH, '-': _TBL_ARITH, '*': _TBL_ARITH, '/': _TBL_ARITH,
    '%': _TBL_MOD,
    '==': _TBL_RELOP, '!=': _TBL_RELOP,
    '<':  _TBL_RELOP, '<=': _TBL_RELOP, '>': _TBL_RELOP, '>=': _TBL_RELOP,
    '||': _TBL_LOGOP, '&&': _TBL_LOGOP,
}


class SemanticError:
    def __init__(self, msg, line=0):
        self.msg  = msg
        self.line = line

    def __str__(self):
        return f"Línea {self.line}: {self.msg}"


class SemanticAnalyzer:
    def __init__(self):
        self.sym_table = SymbolTable()
        self.errors : list[SemanticError] = []

    def analyze(self, node):
        self._check(node)

    # ── helpers ──────────────────────────────────────────────────────────────

    def _err(self, msg, line=0):
        self.errors.append(SemanticError(msg, line))

    # ── verificación de sentencias ────────────────────────────────────────────

    def _check(self, node):
        if   isinstance(node, ProgramNode): self._check(node.block)
        elif isinstance(node, BlockNode):
            for s in node.stmts: self._check(s)
        elif isinstance(node, DeclVarNode):   self._chk_decl(node)
        elif isinstance(node, AssignNode):    self._chk_assign(node)
        elif isinstance(node, IfNode):        self._chk_if(node)
        elif isinstance(node, WhileNode):     self._chk_while(node)
        elif isinstance(node, DoWhileNode):   self._chk_do(node)
        elif isinstance(node, ForNode):       self._chk_for(node)
        elif isinstance(node, SwitchNode):    self._chk_switch(node)
        elif isinstance(node, PrintNode):
            for a in node.args: self._type_of(a)
        elif isinstance(node, InputNode):     self._chk_input(node)
        elif isinstance(node, ReturnNode):
            if node.expr: self._type_of(node.expr)

    def _chk_decl(self, n: DeclVarNode):
        for name, size in n.vars:
            if self.sym_table.lookup(name):
                self._err(f"Variable '{name}' ya fue declarada")
            else:
                self.sym_table.declare(name, n.tipo, size is not None, size)

    def _chk_assign(self, n: AssignNode):
        sym = self.sym_table.lookup(n.var)
        if not sym:
            self._err(f"Variable '{n.var}' no declarada")
            return
        if n.idx is not None:
            if not sym.is_array:
                self._err(f"'{n.var}' no es un arreglo")
            idx_t = self._type_of(n.idx)
            if idx_t not in ('int', 'char'):
                self._err(f"Índice de '{n.var}' debe ser entero, se encontró '{idx_t}'")
        expr_t = self._type_of(n.expr)
        var_t  = sym.tipo
        if expr_t == 'string' and var_t != 'string':
            self._err(f"No se puede asignar cadena a variable de tipo '{var_t}'")
        elif var_t == 'int' and expr_t == 'float':
            self._err(f"Posible pérdida de precisión: asignando float a int '{n.var}'")

    def _chk_if(self, n: IfNode):
        t = self._type_of(n.cond)
        if t == 'string':
            self._err("Condición de if no puede ser de tipo string")
        self._check(n.then_)
        if n.else_: self._check(n.else_)

    def _chk_while(self, n: WhileNode):
        t = self._type_of(n.cond)
        if t == 'string':
            self._err("Condición de while no puede ser de tipo string")
        self._check(n.body)

    def _chk_do(self, n: DoWhileNode):
        self._check(n.body)
        t = self._type_of(n.cond)
        if t == 'string':
            self._err("Condición de do-while no puede ser de tipo string")

    def _chk_for(self, n: ForNode):
        if not self.sym_table.lookup(n.iv):
            self._err(f"Variable de inicialización '{n.iv}' no declarada en for")
        self._type_of(n.ie)
        t = self._type_of(n.cond)
        if t == 'string':
            self._err("Condición de for no puede ser de tipo string")
        if not self.sym_table.lookup(n.uv):
            self._err(f"Variable de actualización '{n.uv}' no declarada en for")
        self._type_of(n.ue)
        self._check(n.body)

    def _chk_switch(self, n: SwitchNode):
        self._type_of(n.expr)
        for val, stmts in n.cases:
            self._type_of(val)
            for s in stmts: self._check(s)
        if n.default_stmts:
            for s in n.default_stmts: self._check(s)

    def _chk_input(self, n: InputNode):
        for name, idx in n.vars:
            sym = self.sym_table.lookup(name)
            if not sym:
                self._err(f"Variable '{name}' no declarada en input")
            elif idx is not None:
                idx_t = self._type_of(idx)
                if idx_t not in ('int', 'char'):
                    self._err(f"Índice de '{name}' debe ser entero")

    # ── tipo de una expresión ─────────────────────────────────────────────────

    def _type_of(self, node) -> str:
        if isinstance(node, ConstNode):
            return 'float' if node.kind == 'real' else node.kind

        if isinstance(node, VarNode):
            sym = self.sym_table.lookup(node.name)
            if not sym:
                self._err(f"Variable '{node.name}' no declarada")
                return 'int'
            if node.idx is not None:
                if not sym.is_array:
                    self._err(f"'{node.name}' no es un arreglo")
                idx_t = self._type_of(node.idx)
                if idx_t not in ('int', 'char'):
                    self._err(f"Índice de '{node.name}' debe ser entero")
            return sym.tipo

        if isinstance(node, UnOpNode):
            t = self._type_of(node.operand)
            if node.op == '!':
                if t == 'string':
                    self._err("Operador '!' no aplicable a tipo string")
                return 'int'
            if t == 'string':
                self._err(f"Operador '{node.op}' no aplicable a tipo string")
            return t

        if isinstance(node, BinOpNode):
            lt = self._type_of(node.left)
            rt = self._type_of(node.right)
            tbl = TYPE_TABLES.get(node.op)
            if tbl is None:
                return 'int'
            result = tbl.get((lt, rt))
            if result is None:
                self._err(
                    f"Operación '{node.op}' no válida entre "
                    f"'{lt}' y '{rt}'")
                return 'int'
            return result

        return 'int'


# ══════════════════════════════════════════════════════════════════════════════
#  IMPRESOR DEL ÁRBOL SINTÁCTICO
# ══════════════════════════════════════════════════════════════════════════════

class ASTPrinter:
    """Imprime el AST en formato de árbol con ramas."""

    def build(self, node, prefix='', is_last=True) -> list[str]:
        lines      = []
        connector  = '`-- ' if is_last else '+-- '
        child_pfx  = prefix + ('    ' if is_last else '|   ')

        lines.append(prefix + connector + self._label(node))

        children = self._children(node)
        for i, child in enumerate(children):
            lines += self.build(child, child_pfx, i == len(children) - 1)
        return lines

    # ── etiqueta del nodo ─────────────────────────────────────────────────────

    def _label(self, node) -> str:
        if isinstance(node, ProgramNode):
            return f'PROGRAM  name="{node.name}"'
        if isinstance(node, BlockNode):
            return f'BLOCK  ({len(node.stmts)} instrucciones)'
        if isinstance(node, DeclVarNode):
            vs = ', '.join(f"{n}[{s}]" if s else n for n, s in node.vars)
            return f'DECL_VAR  tipo={node.tipo}  vars=({vs})'
        if isinstance(node, AssignNode):
            idx = '[expr]' if node.idx else ''
            return f'ASSIGN  {node.var}{idx} = ...'
        if isinstance(node, IfNode):
            return 'IF' + (' / ELSE' if node.else_ else '')
        if isinstance(node, WhileNode):
            return 'WHILE'
        if isinstance(node, DoWhileNode):
            return 'DO_WHILE'
        if isinstance(node, ForNode):
            return f'FOR  ({node.iv}=init ; cond ; {node.uv}=update)'
        if isinstance(node, SwitchNode):
            return f'SWITCH  ({len(node.cases)} case(s))'
        if isinstance(node, PrintNode):
            return f'PRINT  ({len(node.args)} arg(s))'
        if isinstance(node, InputNode):
            vs = ', '.join(n for n, _ in node.vars)
            return f'INPUT  ({vs})'
        if isinstance(node, ReturnNode):
            return 'RETURN'
        if isinstance(node, BinOpNode):
            return f'BINOP  [{node.op}]'
        if isinstance(node, UnOpNode):
            return f'UNOP   [{node.op}]'
        if isinstance(node, VarNode):
            idx = '[idx]' if node.idx else ''
            return f'VAR  {node.name}{idx}'
        if isinstance(node, ConstNode):
            return f'CONST  ({node.kind})  {node.value!r}'
        return type(node).__name__

    # ── hijos del nodo ────────────────────────────────────────────────────────

    def _children(self, node) -> list:
        if isinstance(node, ProgramNode):   return [node.block]
        if isinstance(node, BlockNode):     return node.stmts
        if isinstance(node, DeclVarNode):   return []
        if isinstance(node, AssignNode):
            ch = []
            if node.idx: ch.append(node.idx)
            ch.append(node.expr)
            return ch
        if isinstance(node, IfNode):
            ch = [node.cond, node.then_]
            if node.else_: ch.append(node.else_)
            return ch
        if isinstance(node, WhileNode):     return [node.cond, node.body]
        if isinstance(node, DoWhileNode):   return [node.body, node.cond]
        if isinstance(node, ForNode):       return [node.ie, node.cond, node.ue, node.body]
        if isinstance(node, SwitchNode):
            ch = [node.expr]
            for val, stmts in node.cases:
                ch.append(val)
                ch += stmts
            if node.default_stmts: ch += node.default_stmts
            return ch
        if isinstance(node, PrintNode):     return node.args
        if isinstance(node, InputNode):     return []
        if isinstance(node, ReturnNode):    return [node.expr] if node.expr else []
        if isinstance(node, BinOpNode):     return [node.left, node.right]
        if isinstance(node, UnOpNode):      return [node.operand]
        if isinstance(node, VarNode):       return [node.idx] if node.idx else []
        return []


# ══════════════════════════════════════════════════════════════════════════════
#  MENÚ  /  INTERFAZ
# ══════════════════════════════════════════════════════════════════════════════

_ARITH_TYPES    = {TK_PLUS, TK_MINUS, TK_TIMES, TK_DIVIDE, TK_MOD}
_LOGIC_TYPES    = {TK_OR, TK_AND, TK_NOT, TK_EQ, TK_NEQ, TK_LT, TK_LE, TK_GE, TK_GT}
_DELIM_TYPES    = {TK_LPAREN, TK_RPAREN, TK_LBRACKET, TK_RBRACKET,
                   TK_LBRACE, TK_RBRACE, TK_SEMICOLON, TK_COMMA}
_RESERVED_TYPES = {TK_CHAR, TK_INT, TK_FLOAT, TK_IF, TK_ELSE, TK_FOR,
                   TK_WHILE, TK_DO, TK_RETURN, TK_SWITCH, TK_PROGRAM,
                   TK_PRINT, TK_INPUT, TK_CASE, TK_DEFAULT}


def _categorize(tokens):
    idents, int_c, real_c, strings, arith, logic, res, delims = ([] for _ in range(8))
    seen = set()
    for tok in tokens:
        if tok.type == TK_EOF: continue
        key = (tok.type, tok.value)
        if key in seen: continue
        seen.add(key)
        if tok.type == TK_ID:                           idents.append(tok.value)
        elif tok.type in (TK_INT_CONST, TK_HEX_CONST): int_c.append(tok.value)
        elif tok.type == TK_REAL_CONST:                 real_c.append(tok.value)
        elif tok.type == TK_STRING:                     strings.append(tok.value)
        elif tok.type in _ARITH_TYPES:                  arith.append(tok.value)
        elif tok.type in _LOGIC_TYPES:                  logic.append(tok.value)
        elif tok.type in _RESERVED_TYPES:               res.append(tok.value)
        elif tok.type in _DELIM_TYPES:                  delims.append(tok.value)
    return idents, int_c, real_c, strings, arith, logic, res, delims


def _print_list(title, items):
    print(f"\n{'═'*55}")
    print(f"  {title}")
    print(f"{'═'*55}")
    if not items:
        print("  (ninguno)")
    else:
        for i, v in enumerate(items, 1):
            print(f"  {i:>3}.  {v!r}")


def _show_menu():
    print("""
╔══════════════════════════════════════════════╗
║       COMPILADOR PSEUDO-C — MENÚ PRINCIPAL   ║
╠══════════════════════════════════════════════╣
║  1. Lista de Identificadores                 ║
║  2. Lista de Constantes Enteras              ║
║  3. Lista de Constantes Reales               ║
║  4. Lista de Cadenas                         ║
║  5. Lista de Operadores Aritméticos          ║
║  6. Lista de Operadores Lógicos/Relacionales ║
║  7. Lista de Palabras Reservadas             ║
║  8. Lista de Delimitadores                   ║
║  9. Lista de TODOS los componentes léxicos   ║
║ 10. Mostrar Árbol Sintáctico (AST)           ║
║ 11. Mostrar Análisis Semántico               ║
║ 12. Mostrar Código Intermedio (Cuádruplos)   ║
║ 13. Ejecutar el programa                     ║
║ 14. Salir                                    ║
╚══════════════════════════════════════════════╝""")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main():
    # Forzar UTF-8 en la consola de Windows
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stdin, 'reconfigure'):
        sys.stdin.reconfigure(encoding='utf-8', errors='replace')

    print("╔══════════════════════════════════════════════╗")
    print("║    COMPILADORES — Analizador PseudoC         ║")
    print("╚══════════════════════════════════════════════╝")

    # Obtener ruta del archivo fuente
    if len(sys.argv) >= 2:
        filepath = sys.argv[1]
    else:
        filepath = input("\nRuta del archivo fuente: ").strip().strip('"')

    if not os.path.isfile(filepath):
        print(f"\nError: archivo no encontrado → '{filepath}'")
        sys.exit(1)

    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        source = f.read()

    print(f"\nAnalizando: {filepath}\n")

    # ── ANÁLISIS LÉXICO ──────────────────────────────────────────────────────
    lexer  = Lexer(source)
    tokens = lexer.tokenize()

    if lexer.errors:
        print("─── ERRORES LÉXICOS ────────────────────────────")
        for e in lexer.errors:
            print(f"  Línea {e.line}: {e}  [carácter: '{e.char}']")
        print()

    display_tokens = [t for t in tokens if t.type != TK_EOF]

    # ── ANÁLISIS SINTÁCTICO ──────────────────────────────────────────────────
    ast          = None
    parse_errors = []
    parser       = Parser(tokens)
    try:
        ast = parser.parse()
    except ParseError as e:
        parse_errors.append(e)
        print("─── ERRORES SINTÁCTICOS ────────────────────────")
        print(f"  Línea {e.line}: {e}")
        print()

    # ── ANÁLISIS SEMÁNTICO ───────────────────────────────────────────────────
    sema = None
    if ast:
        sema = SemanticAnalyzer()
        sema.analyze(ast)
        if sema.errors:
            print("─── ERRORES SEMÁNTICOS ─────────────────────────")
            for e in sema.errors:
                print(f"  {e}")
            print()

    # ── CÓDIGO INTERMEDIO ────────────────────────────────────────────────────
    codegen = None
    if ast:
        codegen = CodeGen()
        try:
            codegen.generate(ast)
        except Exception as e:
            print(f"Error en generación de código: {e}")

    ok = not lexer.errors and not parse_errors and ast and (not sema or not sema.errors)
    if ok:
        print("✔ Análisis completado sin errores.\n")

    # ── Categorías léxicas ───────────────────────────────────────────────────
    cats = _categorize(display_tokens)   # 8 listas

    # ── BUCLE DE MENÚ ────────────────────────────────────────────────────────
    while True:
        _show_menu()
        try:
            choice = input("  Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo…")
            break

        if choice == '1':
            _print_list("IDENTIFICADORES", cats[0])
        elif choice == '2':
            _print_list("CONSTANTES ENTERAS (incluye Hex)", cats[1])
        elif choice == '3':
            _print_list("CONSTANTES REALES", cats[2])
        elif choice == '4':
            _print_list("CADENAS", cats[3])
        elif choice == '5':
            _print_list("OPERADORES ARITMÉTICOS", cats[4])
        elif choice == '6':
            _print_list("OPERADORES LÓGICOS / RELACIONALES", cats[5])
        elif choice == '7':
            _print_list("PALABRAS RESERVADAS", cats[6])
        elif choice == '8':
            _print_list("DELIMITADORES", cats[7])
        elif choice == '9':
            print(f"\n{'═'*75}")
            print(f"  {'#':<5} {'TIPO':<20} {'CÓD':<6} {'LEXEMA':<25} LÍNEA")
            print(f"  {'─'*70}")
            for i, tok in enumerate(display_tokens, 1):
                print(f"  {i:<5} {tok.type:<20} {tok.code:<6} {tok.value!r:<25} {tok.line}")

        # ── opción 10: árbol sintáctico ──────────────────────────────────────
        elif choice == '10':
            if ast:
                print(f"\n{'═'*60}")
                print("  ÁRBOL SINTÁCTICO (AST)")
                print(f"{'═'*60}")
                printer = ASTPrinter()
                # raíz sin conector previo
                lines = []
                lines.append(printer._label(ast))
                children = printer._children(ast)
                for i, child in enumerate(children):
                    lines += printer.build(child, '', i == len(children) - 1)
                for ln in lines:
                    print(' ', ln)
            else:
                print("\n  No hay árbol disponible (errores de análisis).")

        # ── opción 11: análisis semántico ────────────────────────────────────
        elif choice == '11':
            if sema:
                print(f"\n{'═'*65}")
                print("  TABLA DE TIPOS POR OPERACIÓN")
                print(f"{'═'*65}")
                ops_info = [
                    ('+', '-', '*', '/', 'Aritméticos (+,-,*,/)'),
                    ('%',                'Módulo (%)'),
                    ('==', '!=', '<', '<=', '>', '>=', 'Relacionales'),
                    ('||', '&&',         'Lógicos (||,&&)'),
                ]
                for row in ops_info:
                    *ops, label = row
                    tbl = TYPE_TABLES[ops[0]]
                    print(f"\n  {label}")
                    print(f"  {'Izq\\Der':<10} {'int':<10} {'float':<10} {'char':<10}")
                    print(f"  {'─'*42}")
                    for lt in ('int', 'float', 'char'):
                        row_str = f"  {lt:<10}"
                        for rt in ('int', 'float', 'char'):
                            res = tbl.get((lt, rt), 'ERROR')
                            row_str += f" {res:<10}"
                        print(row_str)

                print(f"\n{'═'*65}")
                print("  TABLA DE SÍMBOLOS")
                print(f"{'═'*65}")
                print(f"  {'NOMBRE':<20} {'TIPO':<10} {'ARREGLO':<10} {'TAMAÑO'}")
                print(f"  {'─'*50}")
                for sym in sema.sym_table.all_symbols():
                    arr  = 'Sí' if sym.is_array else 'No'
                    size = str(sym.size) if sym.size else '-'
                    print(f"  {sym.name:<20} {sym.tipo:<10} {arr:<10} {size}")

                print(f"\n{'═'*65}")
                print("  ERRORES SEMÁNTICOS")
                print(f"{'═'*65}")
                if sema.errors:
                    for e in sema.errors:
                        print(f"  ⚠  {e}")
                else:
                    print("  Sin errores semánticos.")
            else:
                print("\n  No hay análisis semántico (errores de análisis previos).")

        # ── opción 12: código intermedio ─────────────────────────────────────
        elif choice == '12':
            if codegen and codegen.quads:
                print(f"\n{'═'*65}")
                print("  CÓDIGO INTERMEDIO (CUÁDRUPLOS)")
                print(f"{'═'*65}")
                print(f"  {'#':<5} {'OP':<12} {'ARG1':<16} {'ARG2':<12} RESULTADO")
                print(f"  {'─'*62}")
                for i, q in enumerate(codegen.quads, 1):
                    print(f"  {i:<5} {q.op:<12} {str(q.a1):<16} {str(q.a2):<12} {q.res}")
            else:
                print("\n  No hay código intermedio disponible.")

        # ── opción 13: ejecutar ──────────────────────────────────────────────
        elif choice == '13':
            if ast:
                print(f"\n{'═'*50}")
                print("  EJECUTANDO PROGRAMA")
                print(f"{'═'*50}\n")
                interp = Interpreter()
                try:
                    interp.run(ast)
                    print("\n  [Programa terminado correctamente]")
                except KeyboardInterrupt:
                    print("\n\n  [Ejecución interrumpida por el usuario]")
                except ZeroDivisionError as e:
                    print(f"\n  Error en ejecución: {e}")
                except IndexError:
                    print("\n  Error en ejecución: índice fuera de rango")
                except Exception as e:
                    print(f"\n  Error en ejecución: {e}")
            else:
                print("\n  No se puede ejecutar: hay errores de análisis.")

        elif choice == '14':
            print("\n  ¡Hasta pronto!\n")
            break
        else:
            print("\n  Opción no válida.")


if __name__ == '__main__':
    main()
