"""
编译器优化

优化遍 (Optimization Passes):
    LLVM 有 100+ 优化遍, 分为分析和变换两类

常量折叠 (Constant Folding):
    编译时计算常量表达式
    int x = 2 + 3 * 4  →  int x = 14

常量传播 (Constant Propagation):
    用常量值替换变量引用
    x = 42; y = x + 1  →  y = 43

死代码消除 (Dead Code Elimination, DCE):
    删除结果从未被使用的代码
    x = expensive(); // x 从未被使用 → 删除整行!

公共子表达式消除 (CSE):
    避免重复计算相同表达式
    a = b + c; d = b + c  →  t = b + c; a = t; d = t

循环优化:
    循环不变量外提 (LICM):  移出循环中不变的计算
    循环展开 (Unrolling):    复制循环体减少分支
    强度削减 (Strength Reduction):  x*8 → x<<3

内联 (Inlining):
    将函数调用替换为函数体 → 消除调用开销
    缺点: 代码膨胀 (code bloat)

尾调用优化 (TCO):
    函数最后一条是 return f(...) → 复用当前栈帧
    递归 → 循环! (无限递归不爆栈)
"""

class Optimizer:
    def __init__(self, ir_code):
        self.ir = ir_code

    def constant_folding(self):
        """常量折叠: 计算编译时已知的表达式"""
        optimized = []
        for instr in self.ir:
            # 简单模式匹配: t = const op const
            parts = instr.split()
            if len(parts) >= 5 and parts[1] == '=':
                try:
                    left = int(parts[2])
                    op = parts[3]
                    right = int(parts[4])
                    if op == '+': result = left + right
                    elif op == '-': result = left - right
                    elif op == '*': result = left * right
                    elif op == '/' and right != 0: result = left // right
                    else: raise ValueError
                    optimized.append(f"{parts[0]} = {result}  # folded")
                    continue
                except (ValueError, IndexError):
                    pass
            optimized.append(instr)
        return optimized

    def dead_code_elimination(self, instructions):
        """死代码消除: 移除无用的赋值"""
        used = set()
        for instr in instructions:
            parts = instr.split()
            for p in parts[2:]:  # 操作数
                if not p.isdigit() and p != '=' and p != '#':
                    used.add(p.strip('#'))
        return [i for i in instructions
                if i.split()[0] in used or '=' not in i]

def main():
    print("=" * 48)
    print("  编译器优化")
    print("=" * 48 + "\n")

    ir = [
        "t1 = 2 + 3",
        "t2 = t1 * 4",
        "t3 = 100 + 200  # unused!",
        "t4 = t2 + 1",
        "return t4"
    ]

    opt = Optimizer(ir)
    print(f"[原始 IR]")
    for i in ir: print(f"  {i}")

    folded = opt.constant_folding()
    print(f"\n[常量折叠后]")
    for i in folded: print(f"  {i}")

    dead = opt.dead_code_elimination(folded)
    print(f"\n[死代码消除后]")
    for i in dead: print(f"  {i}")

    print(f"\n[优化等级 (gcc/clang)]")
    print(f"  -O0: 无优化 (调试用)")
    print(f"  -O1: 基本优化 (不增加编译时间太多)")
    print(f"  -O2: 标准优化 (release 默认)")
    print(f"  -O3: 激进优化 (循环展开, 向量化)")
    print(f"  -Os: 优化代码大小 (嵌入式)")
    print(f"  -Oz: 极致压缩大小")

if __name__ == "__main__":
    main()
