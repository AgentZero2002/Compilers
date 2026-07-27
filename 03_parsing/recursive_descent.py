"""
递归下降语法分析 (Recursive Descent Parsing)

最直观的自顶向下解析法: 每个非终结符 = 一个函数。

LL(1) 文法:
    L: Left-to-right scan
    L: Leftmost derivation
    1: 1 token lookahead

    LL(1) 要求: FIRST 集互不相交 (无回溯)
    消除左递归: A → Aα | β  ⇒  A → βA', A' → αA' | ε
    提取左公因子: A → αβ | αγ  ⇒  A → αA', A' → β | γ

递归下降解析器直接对应 EBNF 文法:
    expr     → term (('+'|'-') term)*
    term     → factor (('*'|'/') factor)*
    factor   → NUM | '(' expr ')' | '-' factor

优先级 (Precedence):
    从低到高通过递归层次体现
    expr → term → factor → primary
    + - 在 expr 层
    * / 在 term 层
    括号/负号在 factor 层

结合性 (Associativity):
    左结合 (a-b-c = (a-b)-c): while 循环 (不是尾递归)
    右结合 (a=b=c = a=(b=c)): 尾递归
"""

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected_type=None):
        tok = self.peek()
        if tok is None:
            raise SyntaxError("Unexpected end of input")
        if expected_type and tok.type != expected_type:
            raise SyntaxError(f"Expected {expected_type}, got {tok}")
        self.pos += 1
        return tok

    # ==================== Grammar Rules ====================
    # expr → term (('+'|'-') term)*
    def parse_expr(self):
        left = self.parse_term()
        while self.peek() and self.peek().value in ('+', '-'):
            op = self.consume().value
            right = self.parse_term()
            left = {"type": "BinaryOp", "op": op,
                    "left": left, "right": right}
        return left

    # term → factor (('*'|'/') factor)*
    def parse_term(self):
        left = self.parse_factor()
        while self.peek() and self.peek().value in ('*', '/'):
            op = self.consume().value
            right = self.parse_factor()
            left = {"type": "BinaryOp", "op": op,
                    "left": left, "right": right}
        return left

    # factor → NUM | '(' expr ')' | '-' factor
    def parse_factor(self):
        tok = self.peek()
        if tok.value == '-':
            self.consume()
            return {"type": "UnaryOp", "op": "-",
                    "operand": self.parse_factor()}
        elif tok.value == '(':
            self.consume()
            expr = self.parse_expr()
            self.consume()  # expect ')'
            return expr
        elif tok.type.name == 'NUM':
            self.consume()
            return {"type": "Literal", "value": tok.value}
        else:
            raise SyntaxError(f"Unexpected token: {tok}")

    def parse(self):
        return self.parse_expr()

# 简化 Token 类 (不需要完整的 Lexer)
class Token:
    def __init__(self, type_name, value):
        self.type = type(type_name, (), {})
        self.type.name = type_name
        self.value = value
    def __repr__(self): return f"Token({self.type.name},'{self.value}')"

def evaluate_ast(node):
    """解释执行 AST"""
    if node["type"] == "Literal":
        return node["value"]
    elif node["type"] == "BinaryOp":
        left = evaluate_ast(node["left"])
        right = evaluate_ast(node["right"])
        if node["op"] == '+': return left + right
        if node["op"] == '-': return left - right
        if node["op"] == '*': return left * right
        if node["op"] == '/': return left // right
    elif node["type"] == "UnaryOp":
        return -evaluate_ast(node["operand"])
    raise ValueError(f"Unknown node: {node}")

def main():
    print("=" * 48)
    print("  递归下降语法分析 (LL(1))")
    print("=" * 48 + "\n")

    tests = [
        ("2 + 3", [("NUM",2),("PLUS","+"),("NUM",3),("EOF","")]),
        ("2 + 3 * 4", [("NUM",2),("PLUS","+"),("NUM",3),
         ("STAR","*"),("NUM",4),("EOF","")]),
        ("(1 + 2) * 3", [("LPAREN","("),("NUM",1),("PLUS","+"),
         ("NUM",2),("RPAREN",")"),("STAR","*"),("NUM",3),("EOF","")]),
    ]

    for expr_str, token_specs in tests:
        tokens = [Token(t, v) for t, v in token_specs]
        parser = Parser(tokens)
        ast = parser.parse()
        result = evaluate_ast(ast)
        print(f"  '{expr_str}' → {result} (AST: {ast})")

    print(f"\n[LL(1) vs LR(1)]")
    print(f"  LL: 简单(手写), 需左递归消除, 文法受限")
    print(f"  LR: 强大(yacc/bison), 自动处理任何CFG, 表驱动")

if __name__ == "__main__":
    main()
