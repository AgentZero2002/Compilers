"""
静态分析 — 数据流分析 (Dataflow Analysis)

数据流分析 = 在 CFG (控制流图) 上传播信息,
用于编译器优化和程序验证。

分析类型:
    Reaching Definitions: 哪些定义到达某点?
    Liveness Analysis:    哪些变量在之后会被用到?
    Available Expressions: 哪些表达式已经被计算过?
    Constant Propagation:  哪些变量在某个点是常量?

Liveness Analysis (活性分析):
    变量 x 在点 p 是"活"的 ⟺ 存在一条从 p 出发的路径,
    在某处使用 x, 且没有在中间重新定义 x

    这是寄存器分配的基础! 同一时间不活跃的变量可以复用同一寄存器

    数据流方程 (向后分析):
        LIVE_out[B] = ∪_{S∈succ(B)} LIVE_in[S]
        LIVE_in[B]  = USE[B] ∪ (LIVE_out[B] - DEF[B])

        其中 USE[B] = 在块 B 中"被使用但在定义前"的变量
              DEF[B] = 在块 B 中"被定义"的变量

    迭代求解: 从所有 LIVE = ∅ 开始, 反复计算直到不动点

抽象解释 (Abstract Interpretation):
    用"抽象域" (区间, 符号, 带符号...) 近似程序行为
    保证: 不遗漏任何真实行为 (soundness)
    代价: 可能有误报 (精度损失)

    例: 区间分析
        真实值: x ∈ [1, 5]
        抽象值: x ∈ [1, 10] (可能过估, 但安全)
"""

def liveness_analysis(cfg, uses, defs):
    """简化的活性分析 (不动点迭代)"""
    blocks = list(cfg.keys())
    # 初始化
    live_in = {b: set() for b in blocks}
    live_out = {b: set() for b in blocks}

    changed = True
    while changed:
        changed = False
        for B in blocks:
            # LIVE_out[B] = ∪ LIVE_in[succ]
            new_out = set()
            for succ in cfg.get(B, []):
                new_out |= live_in[succ]

            if new_out != live_out[B]:
                live_out[B] = new_out
                changed = True

            # LIVE_in[B] = USE[B] ∪ (LIVE_out[B] - DEF[B])
            new_in = uses.get(B, set()) | (live_out[B] - defs.get(B, set()))
            if new_in != live_in[B]:
                live_in[B] = new_in
                changed = True

    return live_in, live_out

def main():
    print("=" * 48)
    print("  数据流分析 — Liveness")
    print("=" * 48 + "\n")

    # 简单的 CFG: B1 → B2 → B3
    cfg = {1: [2], 2: [3], 3: []}
    uses = {1: set(), 2: {"x"}, 3: {"y"}}  # 使用在定义之前
    defs = {1: {"x"}, 2: {"y"}, 3: set()}

    live_in, live_out = liveness_analysis(cfg, uses, defs)

    print(f"[Control Flow Graph] 1→2→3\n")
    print(f"  Block  USE        DEF        LIVE_in    LIVE_out")
    for b in [1, 2, 3]:
        print(f"  B{b}     {str(uses[b]):10} {str(defs[b]):10} "
              f"{str(live_in[b]):10} {str(live_out[b]):10}")

    print(f"\n[含义]")
    print(f"  B1: x defined → not live out (no use before redef)")
    print(f"  B2: x used, y defined → x live at B2 in")
    print(f"  B3: y used → y live at B2 out → B2 的 y 不能死!")

if __name__ == "__main__":
    main()
