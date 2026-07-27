"""
词法分析器实现 (Lexer / Scanner)

手写词法分析器 = 编译器中最简单但也最重要的部分。
把源代码字符串 → Token 流。

Token 定义:
    type: INT, FLOAT, ID, NUM, IF, ELSE, WHILE, RETURN, ...
    value: (数字值或字符串名)
    line, col: 位置信息 (用于错误报告)

最长匹配原则 (Longest Match / Maximal Munch):
    当多个 Token 前缀匹配时, 选最长的那个
    例: "int x = 42;"
      'i' → 可能是 ID? 继续读 → "int" → 匹配关键字 INT
      '4' → 数字 → "42" → NUM

关键字 vs 标识符:
    关键字: 保留字 (if, else, while, ...) → 在识别 ID 后查表
    标识符: 用户定义的变量名 → 正则: [a-zA-Z_][a-zA-Z0-9_]*

错误恢复 (Panic Mode):
    遇到非法字符 → 跳过直到下一行 / 分号
    例: "int @ x" → 报错 "@", 跳过继续处理 "x"
"""

from enum import Enum, auto
import re

class TokenType(Enum):
    # 关键字
    INT = auto(); FLOAT = auto(); IF = auto(); ELSE = auto()
    WHILE = auto(); RETURN = auto(); VOID = auto()
    # 标识符/字面量
    ID = auto(); NUM = auto(); FLOAT_NUM = auto(); STRING = auto()
    # 运算符
    PLUS = auto(); MINUS = auto(); STAR = auto(); SLASH = auto()
    ASSIGN = auto(); EQ = auto(); NE = auto(); LT = auto(); GT = auto()
    LE = auto(); GE = auto(); AND = auto(); OR = auto(); NOT = auto()
    # 分隔符
    LPAREN = auto(); RPAREN = auto(); LBRACE = auto(); RBRACE = auto()
    SEMI = auto(); COMMA = auto()
    # 特殊
    EOF = auto()

class Token:
    def __init__(self, type, value, line, col):
        self.type = type
        self.value = value
        self.line = line
        self.col = col
    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', {self.line}:{self.col})"

class Lexer:
    KEYWORDS = {
        "int": TokenType.INT, "float": TokenType.FLOAT,
        "if": TokenType.IF, "else": TokenType.ELSE,
        "while": TokenType.WHILE, "return": TokenType.RETURN,
        "void": TokenType.VOID,
    }

    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def peek(self):
        return self.source[self.pos] if self.pos < len(self.source) else '\0'

    def advance(self):
        ch = self.peek()
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def skip_whitespace(self):
        while self.peek() in ' \t\n\r':
            self.advance()

    def skip_comment(self):
        if self.peek() == '/' and self.pos + 1 < len(self.source):
            if self.source[self.pos + 1] == '/':
                while self.peek() not in ('\n', '\0'):
                    self.advance()
            elif self.source[self.pos + 1] == '*':
                self.advance(); self.advance()
                while self.peek() != '\0':
                    if self.peek() == '*' and self.pos + 1 < len(self.source) \
                       and self.source[self.pos + 1] == '/':
                        self.advance(); self.advance(); return
                    self.advance()

    def read_number(self):
        start = self.pos
        self.advance()  # 跳过第一个数字
        while self.peek().isdigit():
            self.advance()
        if self.peek() == '.':
            self.advance()
            while self.peek().isdigit():
                self.advance()
            return Token(TokenType.FLOAT_NUM,
                        float(self.source[start:self.pos]), self.line, self.col)
        return Token(TokenType.NUM,
                    int(self.source[start:self.pos]), self.line, self.col)

    def read_id_or_keyword(self):
        start = self.pos
        self.advance()
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()
        word = self.source[start:self.pos]
        tok_type = self.KEYWORDS.get(word, TokenType.ID)
        return Token(tok_type, word, self.line, self.col)

    def read_string(self):
        self.advance()  # 跳过开引号
        start = self.pos
        while self.peek() not in ('"', '\0'):
            self.advance()
        s = self.source[start:self.pos]
        self.advance()  # 跳过闭引号
        return Token(TokenType.STRING, s, self.line, self.col)

    def next_token(self):
        while self.peek() != '\0':
            self.skip_whitespace()
            ch = self.peek()

            if ch == '\0': break

            # 注释
            if ch == '/' and self.pos + 1 < len(self.source) \
               and self.source[self.pos + 1] in '/*':
                self.skip_comment()
                continue

            # 数字
            if ch.isdigit():
                return self.read_number()

            # 标识符/关键字
            if ch.isalpha() or ch == '_':
                return self.read_id_or_keyword()

            # 字符串
            if ch == '"':
                return self.read_string()

            # 运算符 (两字符优先)
            if ch == '=' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '=':
                    self.advance(); self.advance()
                    return Token(TokenType.EQ, '==', self.line, self.col)
            if ch == '!' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '=':
                    self.advance(); self.advance()
                    return Token(TokenType.NE, '!=', self.line, self.col)
            if ch == '<' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '=':
                    self.advance(); self.advance()
                    return Token(TokenType.LE, '<=', self.line, self.col)
            if ch == '>' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '=':
                    self.advance(); self.advance()
                    return Token(TokenType.GE, '>=', self.line, self.col)
            if ch == '&' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '&':
                    self.advance(); self.advance()
                    return Token(TokenType.AND, '&&', self.line, self.col)
            if ch == '|' and self.pos + 1 < len(self.source):
                if self.source[self.pos + 1] == '|':
                    self.advance(); self.advance()
                    return Token(TokenType.OR, '||', self.line, self.col)

            # 单字符
            singles = {
                '+': TokenType.PLUS, '-': TokenType.MINUS,
                '*': TokenType.STAR, '/': TokenType.SLASH,
                '=': TokenType.ASSIGN, '<': TokenType.LT, '>': TokenType.GT,
                '!': TokenType.NOT, '(': TokenType.LPAREN, ')': TokenType.RPAREN,
                '{': TokenType.LBRACE, '}': TokenType.RBRACE,
                ';': TokenType.SEMI, ',': TokenType.COMMA,
            }
            if ch in singles:
                self.advance()
                return Token(singles[ch], ch, self.line, self.col)

            # 错误
            print(f"  Lexer error: unexpected char '{ch}' at "
                  f"{self.line}:{self.col}")
            self.advance()

        return Token(TokenType.EOF, '', self.line, self.col)

    def tokenize(self):
        tokens = []
        while True:
            tok = self.next_token()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens

def main():
    print("=" * 48)
    print("  词法分析器 (Lexer)")
    print("=" * 48 + "\n")

    source = "int main() {\n    int x = 42;\n    if (x >= 10)\n        return x;\n}"
    print(f"[Source]\n{source}\n")

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    print(f"[Tokens] ({len(tokens)} total)")
    for t in tokens:
        print(f"  {t}")

if __name__ == "__main__":
    main()
