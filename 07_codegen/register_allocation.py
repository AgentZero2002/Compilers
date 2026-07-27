"""
寄存器分配 (Register Allocation) — 图着色

问题: 无限虚拟寄存器 → 有限的 k 个物理寄存器 (x86: 16, ARM: 32)

图着色法 (Chaitin/Briggs):
    1. 构建干涉图 (Interference Graph)
       节点 = 虚拟寄存器 (live range)
       边 = 两个 live range 同时活跃 → 不能分到同一寄存器

    2. 简化 (Simplify):
       找度 < k 的节点 → 推入栈 → 从图中移除
       如果找不到度 < k 的 → 溢出 (spill) 一个节点到内存

    3. 选择 (Select):
       从栈中弹出节点 → 分配一个不与邻居冲突的颜色/寄存器

    4. 如果所有节点都成功着色 → 完成!
       否则 → 插入 spill code (load/store) → 重新来过

线性扫描 (Linear Scan, Poletto 1999):
    按 live range 的起始位置排序 → 一次扫描分配
    更快 (O(n log n) vs O(n²)), 但质量稍低
    HotSpot JIT, V8 使用

Live Range = 从第一次定义到最后一次使用之间的指令范围

实例 (3个寄存器可用):
    a: |=====|        |
    b:   |=====|      |  → 干涉图: a-b, b-c (a 和 c 不干涉!)
    c:         |=====|
    着色: a=reg0, b=reg1, c=reg0 (a和c复用同一寄存器!)
"""

def build_interference(live_ranges):
    """构建干涉图"""
    graph = {v: set() for v in live_ranges}
    names = list(live_ranges.keys())
    for i, v1 in enumerate(names):
        r1_start, r1_end = live_ranges[v1]
        for v2 in names[i+1:]:
            r2_start, r2_end = live_ranges[v2]
            # 两个区间重叠 → 干涉
            if not (r1_end <= r2_start or r2_end <= r1_start):
                graph[v1].add(v2)
                graph[v2].add(v1)
    return graph

def greedy_color(graph, k):
    """贪心着色 (Chaitin 简化版)"""
    # 按度降序 (更可能冲突的先着色)
    order = sorted(graph.keys(), key=lambda v: -len(graph[v]))
    colors = {}
    for v in order:
        used = {colors[n] for n in graph[v] if n in colors}
        for c in range(k):
            if c not in used:
                colors[v] = c
                break
        else:
            colors[v] = "SPILL"  # 溢出!
    return colors

def main():
    print("=" * 48)
    print("  寄存器分配 — 图着色")
    print("=" * 48 + "\n")

    live_ranges = {
        "a": (0, 5),
        "b": (2, 7),
        "c": (5, 10),
        "d": (1, 9),
    }

    print(f"[Live Ranges] {live_ranges}\n")

    graph = build_interference(live_ranges)
    print(f"[Interference Graph]")
    for v, edges in graph.items():
        print(f"  {v}: conflicts with {edges}")

    colors = greedy_color(graph, k=3)
    print(f"\n[Coloring k=3] {colors}")
    spilled = [v for v, c in colors.items() if c == "SPILL"]
    if spilled:
        print(f"  Spilled: {spilled} (需要 spill code)")

    print(f"\n[图着色 vs 线性扫描]")
    print(f"  Chaitin: 全局最优, O(n²), GCC/LLVM -O2")
    print(f"  Linear Scan: O(n log n), V8/HotSpot JIT")

if __name__ == "__main__":
    main()
