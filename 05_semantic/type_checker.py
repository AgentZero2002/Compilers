"""
类型检查 & 符号表 (Type Checking & Symbol Table)

语义分析 = 在 AST 上进行的"一致性检查"。

符号表 (Symbol Table):
    作用域栈: 每进入一个作用域 → push 新表
    Variable: name → (type, scope_level)
    Function:  name → (return_type, param_types)

类型检查:
    表达式类型推导 (bottom-up):
        int + int → int
        float + int → float (提升)
        int + float → ERROR (取决于语言, C 中隐式转换)

    语句类型检查:
        赋值: rhs_type ≤ lhs_type (子类型关系)
        if: condition 必须是 bool
        return: 表达式类型 ≤ 函数返回类型

类型系统:
    静态类型 (C/Java/Rust): 编译时检查, 零运行时开销
    动态类型 (Python/JS): 运行时检查, 更灵活但更慢
    强类型: 不自动转换 (Python, Rust)
    弱类型: 自动转换 (C, JS)
"""

class Symbol:
    def __init__(self, name, sym_type, kind="var"):
        self.name = name
        self.type = sym_type
        self.kind = kind  # var, func, param

class Type:
    INT = "int"; FLOAT = "float"; BOOL = "bool"
    STRING = "string"; VOID = "void"
    @staticmethod
    def is_numeric(t): return t in (Type.INT, Type.FLOAT)
    @staticmethod
    def binary_result(op, t1, t2):
        if not Type.is_numeric(t1) or not Type.is_numeric(t2):
            return None
        if t1 == Type.FLOAT or t2 == Type.FLOAT:
            return Type.FLOAT
        return Type.INT

class SymbolTable:
    def __init__(self):
        self.scopes = [{}]  # 作用域栈

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        self.scopes.pop()

    def define(self, name, sym_type, kind="var"):
        self.scopes[-1][name] = Symbol(name, sym_type, kind)

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def current_scope(self):
        return self.scopes[-1]

class TypeChecker:
    def __init__(self):
        self.symtab = SymbolTable()
        self.errors = []

    def error(self, msg, node=None):
        self.errors.append(msg)

    def visit_literal(self, value):
        if isinstance(value, int): return Type.INT
        if isinstance(value, float): return Type.FLOAT
        if isinstance(value, bool): return Type.BOOL
        return None

    def visit_binary(self, op, left_type, right_type):
        result = Type.binary_result(op, left_type, right_type)
        if result is None:
            self.error(f"Type error: {left_type} {op} {right_type}")
        return result

    def visit_assign(self, name, rhs_type):
        existing = self.symtab.lookup(name)
        if existing is None:
            self.symtab.define(name, rhs_type)
            return rhs_type
        if existing.type != rhs_type:
            if Type.is_numeric(existing.type) and Type.is_numeric(rhs_type):
                pass  # 允许 int ← float (隐式转换)
            else:
                self.error(f"Type mismatch: {name} declared "
                          f"{existing.type}, assigned {rhs_type}")
        return existing.type

def main():
    print("=" * 48)
    print("  类型检查 & 符号表")
    print("=" * 48 + "\n")

    checker = TypeChecker()

    # 模拟类型检查
    tests = [
        ("int x = 42", checker.visit_literal(42)),
        ("float y = 3.14", checker.visit_literal(3.14)),
        ("x + y", checker.visit_binary('+', Type.INT, Type.FLOAT)),
        ("'hello' + 1", checker.visit_binary('+', Type.STRING, Type.INT)),
    ]

    print("[Type Checking]")
    for expr, result in tests:
        status = f"→ {result}" if result else "→ ERROR!"
        print(f"  {expr:20s} {status}")

    print(f"\n[类型系统层级]")
    print(f"  Untyped:     ASM, 无类型")
    print(f"  Weak:        C (int+float=float, 隐式)")
    print(f"  Strong:      Python (int+'str'=ERROR at runtime)")
    print(f"  Static:      Rust (所有类型编译时验证)")

if __name__ == "__main__":
    main()
