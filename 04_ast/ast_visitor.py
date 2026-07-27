"""
抽象语法树 & 访问者模式 (AST & Visitor Pattern)

AST = 源代码的结构化树形表示, 去除了语法糖和分隔符。
Visitor 模式 = 分离数据结构和操作 (开闭原则)。

AST vs CST (Concrete Syntax Tree):
    CST: 包含所有语法细节 (括号, 分号等)
    AST: 只保留语义信息 (去掉括号 — 结构本身就编码了优先级)

访问者模式:
    class Visitor:
        def visit_binary(self, node): ...
        def visit_literal(self, node): ...
        def visit_variable(self, node): ...

    每个 AST 节点实现:
        def accept(self, visitor):
            return visitor.visit_xxx(self)

    这样添加新操作 (type checking, codegen, optimization)
    不需要修改 AST 节点类 → 开闭原则!

LLVM/Clang 中使用:
    clang::RecursiveASTVisitor<T>
    自动遍历整个 AST, 对每种节点调用 VisitXXX()
"""

class ASTNode:
    pass

class Literal(ASTNode):
    def __init__(self, value): self.value = value
    def accept(self, v): return v.visit_literal(self)
    def __repr__(self): return f"Literal({self.value})"

class Variable(ASTNode):
    def __init__(self, name): self.name = name
    def accept(self, v): return v.visit_variable(self)
    def __repr__(self): return f"Var({self.name})"

class BinaryOp(ASTNode):
    def __init__(self, op, left, right):
        self.op = op; self.left = left; self.right = right
    def accept(self, v): return v.visit_binary(self)
    def __repr__(self): return f"({self.left} {self.op} {self.right})"

class Assign(ASTNode):
    def __init__(self, name, expr):
        self.name = name; self.expr = expr
    def accept(self, v): return v.visit_assign(self)
    def __repr__(self): return f"{self.name} = {self.expr}"

class IfStmt(ASTNode):
    def __init__(self, cond, then_branch, else_branch=None):
        self.cond = cond; self.then_branch = then_branch
        self.else_branch = else_branch
    def accept(self, v): return v.visit_if(self)
    def __repr__(self):
        s = f"if ({self.cond}) {{{self.then_branch}}}"
        if self.else_branch: s += f" else {{{self.else_branch}}}"
        return s

class Block(ASTNode):
    def __init__(self, stmts): self.stmts = stmts
    def accept(self, v): return v.visit_block(self)

class FuncDecl(ASTNode):
    def __init__(self, name, params, body):
        self.name = name; self.params = params; self.body = body
    def accept(self, v): return v.visit_funcdecl(self)

# ==================== Visitors ====================

class PrettyPrinter:
    """美化打印"""
    def __init__(self): self.indent = 0
    def visit_literal(self, n): return str(n.value)
    def visit_variable(self, n): return n.name
    def visit_binary(self, n):
        return f"({n.left.accept(self)} {n.op} {n.right.accept(self)})"
    def visit_assign(self, n):
        return f"{n.name} = {n.expr.accept(self)}"
    def visit_if(self, n):
        s = f"if ({n.cond.accept(self)}) {{\n  {n.then_branch.accept(self)}\n}}"
        if n.else_branch: s += f" else {{\n  {n.else_branch.accept(self)}\n}}"
        return s
    def visit_block(self, n):
        return ";\n".join(s.accept(self) for s in n.stmts)
    def visit_funcdecl(self, n):
        return f"def {n.name}({','.join(n.params)}) {{\n{n.body.accept(self)}\n}}"

class Interpreter:
    """解释执行"""
    def __init__(self):
        self.vars = {}
    def visit_literal(self, n): return n.value
    def visit_variable(self, n):
        if n.name not in self.vars:
            raise NameError(f"Undefined: {n.name}")
        return self.vars[n.name]
    def visit_binary(self, n):
        l = n.left.accept(self); r = n.right.accept(self)
        ops = {'+': lambda a,b: a+b, '-': lambda a,b: a-b,
               '*': lambda a,b: a*b, '/': lambda a,b: a/b}
        return ops[n.op](l, r)
    def visit_assign(self, n):
        val = n.expr.accept(self)
        self.vars[n.name] = val
        return val
    def visit_if(self, n):
        if n.cond.accept(self):
            return n.then_branch.accept(self)
        elif n.else_branch:
            return n.else_branch.accept(self)
    def visit_block(self, n):
        result = None
        for s in n.stmts: result = s.accept(self)
        return result
    def visit_funcdecl(self, n): pass  # 简化

def main():
    print("=" * 48)
    print("  AST & Visitor 模式")
    print("=" * 48 + "\n")

    # 构建 AST: x = (1 + 2) * 3
    ast = Assign("x", BinaryOp("*",
        BinaryOp("+", Literal(1), Literal(2)),
        Literal(3)))

    printer = PrettyPrinter()
    print(f"[AST]  {ast}")
    print(f"[Pretty] {ast.accept(printer)}")

    interp = Interpreter()
    result = ast.accept(interp)
    print(f"[Interp] x = {result}, vars = {interp.vars}")

    print(f"\n[Visitor 优势]")
    print(f"  添加新操作 → 新 Visitor (不改 AST 类)")
    print(f"  添加新节点 → 新 AST 类 (不改 Visitor)")

if __name__ == "__main__":
    main()
