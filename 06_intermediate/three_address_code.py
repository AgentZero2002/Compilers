"""
中间表示 — 三地址码 & SSA

三地址码 (TAC — Three-Address Code):
    每条指令最多 3 个操作数: result = op1 op op2
    类似汇编但平台无关

    指令类型:
        x = y op z      (二元运算)
        x = op y        (一元运算)
        x = y           (拷贝)
        goto L           (无条件跳转)
        if x goto L      (条件跳转)
        param x; call f  (函数调用)

SSA (Static Single Assignment):
    每个变量只被赋值一次!
    x₁ = 1       (x 的版本 1)
    x₂ = x₁ + 2  (x 的版本 2)
    if (...) x₃ = ... else x₄ = ...  (两个分支)
    x₅ = φ(x₃, x₄)  ← φ 函数合并两个版本!

    优势:
        - use-def 链直接可见
        - 简化优化 (常量传播、死代码消除)
        - 寄存器分配更容易

LLVM IR:
    %1 = add i32 %a, %b    ← 三地址码 + SSA
    %2 = icmp sgt i32 %1, 0
    br i1 %2, label %then, label %else

GCC GIMPLE:
    三地址表示
    每个表达式拆分为简单操作
    int x = a + b * c → t1 = b * c; x = a + t1
"""

class TACGenerator:
    """AST → 三地址码"""
    def __init__(self):
        self.temp_count = 0
        self.code = []

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def emit(self, instr):
        self.code.append(instr)

    def gen_expr(self, node):
        if node["type"] == "Literal":
            return str(node["value"])
        elif node["type"] == "BinaryOp":
            left = self.gen_expr(node["left"])
            right = self.gen_expr(node["right"])
            temp = self.new_temp()
            self.emit(f"  {temp} = {left} {node['op']} {right}")
            return temp
        elif node["type"] == "UnaryOp":
            opnd = self.gen_expr(node["operand"])
            temp = self.new_temp()
            self.emit(f"  {temp} = {node['op']}{opnd}")
            return temp
        elif node["type"] == "Variable":
            return node["name"]
        return "???"

    def gen_assign(self, name, expr_node):
        val = self.gen_expr(expr_node)
        self.emit(f"  {name} = {val}")

def demo_tac():
    """三地址码示例"""
    gen = TACGenerator()

    print("[AST → TAC 转换]")
    # 表达式: (1 + 2) * 3
    ast = {"type": "BinaryOp", "op": "*",
        "left": {"type": "BinaryOp", "op": "+",
                 "left": {"type": "Literal", "value": 1},
                 "right": {"type": "Literal", "value": 2}},
        "right": {"type": "Literal", "value": 3}}
    result = gen.gen_expr(ast)
    print(f"  Expression: (1 + 2) * 3")
    for instr in gen.code:
        print(instr)
    print(f"  Result in {result}")

def demo_ssa_phi():
    """SSA φ 函数示例"""
    print("\n[SSA φ 函数 — 分支合并]")
    print("  if (cond):")
    print("    x₁ = 1")
    print("  else:")
    print("    x₂ = 2")
    print("  x₃ = φ(x₁, x₂)  ← 根据控制流选 x₁ 或 x₂")
    print("  // 之后使用 x₃ (唯一的版本!)")

def main():
    print("=" * 48)
    print("  三地址码 & SSA (中间表示)")
    print("=" * 48 + "\n")
    demo_tac()
    demo_ssa_phi()

    print("\n[IR 对比]")
    print(f"  {'层次':12} {'示例':20}")
    print(f"  {'HIR(语法树)':12} {'AST with types':20}")
    print(f"  {'MIR(TAC)':12} {'x = y + z':20}")
    print(f"  {'LIR(寄存器)':12} {'r1 = r2 + r3':20}")

if __name__ == "__main__":
    main()
