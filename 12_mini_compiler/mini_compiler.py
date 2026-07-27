"""
迷你编译器 — 端到端实现

一个从简单算术表达式到栈机器字节码的完整编译器。

源语言 (MiniLang):
    x = 1 + 2 * 3
    if (x > 5) { y = x } else { y = 0 }
    支持: 变量赋值, 算术, if-else, while, print

编译器流水线:
    Source → Lexer → Parser → AST → CodeGen → Bytecode → VM

目标: 简单栈机器 (Stack Machine VM)

指令集:
    PUSH n    压入常量 n
    LOAD x    压入变量 x 的值
    STORE x   弹出栈顶 → 存入变量 x
    ADD       弹出两个 → 压入和
    SUB/MUL/DIV 同上
    CMP       比较 (为 IF 准备)
    JMP addr  无条件跳转
    JZ addr   栈顶=0 则跳转
    PRINT     弹出 → 输出
    HALT      停止
"""

from enum import Enum, auto
import sys

# ==================== Lexer ====================
class TokenType(Enum):
    NUM = auto(); ID = auto(); IF = auto(); ELSE = auto()
    WHILE = auto(); PRINT = auto()
    PLUS = auto(); MINUS = auto(); STAR = auto(); SLASH = auto()
    ASSIGN = auto(); GT = auto(); LT = auto(); EQ = auto()
    LPAREN = auto(); RPAREN = auto(); LBRACE = auto(); RBRACE = auto()
    SEMI = auto(); EOF = auto()

class Token:
    def __init__(self, type, value):
        self.type = type; self.value = value
    def __repr__(self): return f"'{self.value}'"

class Lexer:
    KEYWORDS = {"if": TokenType.IF, "else": TokenType.ELSE,
                "while": TokenType.WHILE, "print": TokenType.PRINT}

    def __init__(self, source):
        self.source = source; self.pos = 0

    def peek(self):
        return self.source[self.pos] if self.pos < len(self.source) else '\0'

    def advance(self):
        ch = self.peek(); self.pos += 1; return ch

    def skip_ws(self):
        while self.peek() in ' \t\n\r': self.advance()

    def read_num(self):
        s = self.pos; self.advance()
        while self.peek().isdigit(): self.advance()
        return Token(TokenType.NUM, int(self.source[s:self.pos]))

    def read_id(self):
        s = self.pos; self.advance()
        while self.peek().isalnum() or self.peek() == '_': self.advance()
        word = self.source[s:self.pos]
        return Token(self.KEYWORDS.get(word, TokenType.ID), word)

    def next(self):
        self.skip_ws()
        ch = self.peek()
        if ch == '\0': return Token(TokenType.EOF, '')
        if ch.isdigit(): return self.read_num()
        if ch.isalpha() or ch == '_': return self.read_id()

        singles = {'+': TokenType.PLUS, '-': TokenType.MINUS,
                   '*': TokenType.STAR, '/': TokenType.SLASH,
                   '=': TokenType.ASSIGN, ';': TokenType.SEMI,
                   '(': TokenType.LPAREN, ')': TokenType.RPAREN,
                   '{': TokenType.LBRACE, '}': TokenType.RBRACE,
                   '>': TokenType.GT, '<': TokenType.LT}
        if ch in singles:
            self.advance()
            return Token(singles[ch], ch)

        # ==
        if ch == '=' and self.pos+1 < len(self.source) \
           and self.source[self.pos+1] == '=':
            self.advance(); self.advance()
            return Token(TokenType.EQ, '==')

        self.advance(); return self.next()  # skip unknown

# ==================== Parser (Recursive Descent) ====================
class Parser:
    def __init__(self, source):
        self.lexer = Lexer(source)
        self.tok = self.lexer.next()

    def eat(self, expected=None):
        if expected and self.tok.type != expected:
            raise SyntaxError(f"Expected {expected}, got {self.tok}")
        t = self.tok
        self.tok = self.lexer.next()
        return t

    # expr → term (('+'|'-') term)*
    def expr(self):
        left = self.term()
        while self.tok.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.eat().value
            right = self.term()
            left = ("BinOp", op, left, right)
        return left

    # term → factor (('*'|'/') factor)*
    def term(self):
        left = self.factor()
        while self.tok.type in (TokenType.STAR, TokenType.SLASH):
            op = self.eat().value
            right = self.factor()
            left = ("BinOp", op, left, right)
        return left

    # factor → NUM | ID | '(' expr ')' | '-' factor
    def factor(self):
        if self.tok.type == TokenType.NUM:
            return ("Num", self.eat().value)
        elif self.tok.type == TokenType.ID:
            return ("Var", self.eat().value)
        elif self.tok.type == TokenType.LPAREN:
            self.eat(); e = self.expr(); self.eat(TokenType.RPAREN)
            return e
        elif self.tok.type == TokenType.MINUS:
            self.eat()
            return ("Unary", "-", self.factor())
        raise SyntaxError(f"Unexpected: {self.tok}")

    # compare → expr ('>'|'<'|'==') expr
    def compare(self):
        left = self.expr()
        if self.tok.type in (TokenType.GT, TokenType.LT, TokenType.EQ):
            op = self.eat().value
            right = self.expr()
            return ("Compare", op, left, right)
        return left

    # stmt → ID '=' expr ';' | 'if' '(' compare ')' block ...
    def stmt(self):
        if self.tok.type == TokenType.ID:
            name = self.eat().value
            self.eat(TokenType.ASSIGN)
            val = self.compare()
            self.eat(TokenType.SEMI)
            return ("Assign", name, val)
        elif self.tok.type == TokenType.IF:
            self.eat()
            self.eat(TokenType.LPAREN)
            cond = self.compare()
            self.eat(TokenType.RPAREN)
            then_body = self.block()
            else_body = None
            if self.tok.type == TokenType.ELSE:
                self.eat()
                else_body = self.block()
            return ("If", cond, then_body, else_body)
        elif self.tok.type == TokenType.WHILE:
            self.eat()
            self.eat(TokenType.LPAREN)
            cond = self.compare()
            self.eat(TokenType.RPAREN)
            body = self.block()
            return ("While", cond, body)
        elif self.tok.type == TokenType.PRINT:
            self.eat()
            self.eat(TokenType.LPAREN)
            val = self.compare()
            self.eat(TokenType.RPAREN)
            self.eat(TokenType.SEMI)
            return ("Print", val)
        raise SyntaxError(f"Bad stmt: {self.tok}")

    def block(self):
        self.eat(TokenType.LBRACE)
        stmts = []
        while self.tok.type != TokenType.RBRACE:
            stmts.append(self.stmt())
        self.eat(TokenType.RBRACE)
        return ("Block", stmts)

    def parse(self):
        stmts = []
        while self.tok.type != TokenType.EOF:
            stmts.append(self.stmt())
        return ("Program", stmts)

# ==================== Code Generator ====================
INSTRUCTIONS = []

def emit(op, *args):
    INSTRUCTIONS.append((op,) + args)

def gen(node):
    tag = node[0]
    if tag == "Program":
        for s in node[1]: gen(s)
    elif tag == "Assign":
        gen(node[2])  # value
        emit("STORE", node[1])
    elif tag == "Num":
        emit("PUSH", node[1])
    elif tag == "Var":
        emit("LOAD", node[1])
    elif tag == "BinOp":
        gen(node[2]); gen(node[3])
        op_map = {'+': "ADD", '-': "SUB", '*': "MUL", '/': "DIV"}
        emit(op_map[node[1]])
    elif tag == "Compare":
        gen(node[2]); gen(node[3])
        emit("CMP", node[1])
    elif tag == "If":
        gen(node[1])  # condition
        emit("JZ", 0)  # placeholder
        jz_idx = len(INSTRUCTIONS) - 1
        gen(node[2])  # then
        if node[3]:
            emit("JMP", 0)  # placeholder
            jmp_idx = len(INSTRUCTIONS) - 1
            INSTRUCTIONS[jz_idx] = ("JZ", len(INSTRUCTIONS))
            gen(node[3])  # else
            INSTRUCTIONS[jmp_idx] = ("JMP", len(INSTRUCTIONS))
        else:
            INSTRUCTIONS[jz_idx] = ("JZ", len(INSTRUCTIONS))
    elif tag == "While":
        loop_start = len(INSTRUCTIONS)
        gen(node[1])
        emit("JZ", 0)
        jz_idx = len(INSTRUCTIONS) - 1
        gen(node[2])
        emit("JMP", loop_start)
        INSTRUCTIONS[jz_idx] = ("JZ", len(INSTRUCTIONS))
    elif tag == "Print":
        gen(node[1])
        emit("PRINT")
    elif tag == "Block":
        for s in node[1]: gen(s)

# ==================== VM (Stack Machine) ====================
class VM:
    def __init__(self, code):
        self.code = code
        self.stack = []
        self.vars = {}
        self.ip = 0  # instruction pointer

    def run(self):
        while self.ip < len(self.code):
            instr = self.code[self.ip]
            op = instr[0]
            if op == "PUSH":
                self.stack.append(instr[1])
            elif op == "LOAD":
                self.stack.append(self.vars.get(instr[1], 0))
            elif op == "STORE":
                self.vars[instr[1]] = self.stack.pop()
            elif op == "ADD":
                b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a + b)
            elif op == "SUB":
                b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a - b)
            elif op == "MUL":
                b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a * b)
            elif op == "DIV":
                b, a = self.stack.pop(), self.stack.pop(); self.stack.append(a // b)
            elif op == "CMP":
                b, a = self.stack.pop(), self.stack.pop()
                if instr[1] == '>': r = a > b
                elif instr[1] == '<': r = a < b
                elif instr[1] == '==': r = a == b
                else: r = False
                self.stack.append(1 if r else 0)
            elif op == "JMP":
                self.ip = instr[1]; continue
            elif op == "JZ":
                cond = self.stack.pop()
                if cond == 0: self.ip = instr[1]; continue
            elif op == "PRINT":
                print(f"  OUTPUT: {self.stack.pop()}")
            elif op == "HALT":
                break
            self.ip += 1

# ==================== Main ====================
def compile_and_run(source):
    global INSTRUCTIONS
    INSTRUCTIONS = []

    print(f"[Source]\n  {source}\n")

    parser = Parser(source)
    ast = parser.parse()
    print(f"[AST]\n  {ast}\n")

    gen(ast)
    print(f"[Bytecode] ({len(INSTRUCTIONS)} instructions)")
    for i, instr in enumerate(INSTRUCTIONS):
        print(f"  {i:3d}: {instr}")
    print()

    print(f"[VM Output]")
    vm = VM(INSTRUCTIONS)
    vm.run()

def main():
    print("=" * 48)
    print("  迷你编译器 — 端到端")
    print("  Source → Lex → Parse → CodeGen → VM")
    print("=" * 48 + "\n")

    compile_and_run("x = 1 + 2 * 3; print(x);")

if __name__ == "__main__":
    main()
