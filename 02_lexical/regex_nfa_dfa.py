"""
正则表达式 → NFA → DFA → 词法分析器

理论链条:
    Regex → Thompson构造 → NFA → 子集构造 → DFA → Hopcroft最小化 → 最优DFA

Thompson 构造 (Regex → NFA):
    基本规则:
        ε:     →(s)──ε──→(e)
        a:     →(s)──a──→(e)
        R|S:   并联 (ε分叉)
        RS:    串联
        R*:    ε环 (s→R→e, e→s 的 ε 边)

子集构造 (NFA → DFA):
    每个 DFA 状态 = NFA 状态的一个集合
    ε-closure(s) = 从 s 出发只走 ε 边能到达的所有状态
    move(T, a) = { t' | t∈T, t─a→t' }
    DFA 状态 T' = ε-closure(move(T, a))

DFA 最小化 (Hopcroft):
    划分 → 细化: 如果状态 p,q 在同一个等价类但 move(p,a) 和 move(q,a)
    不在同一类 → 分裂 p 和 q 到不同类
    直到不再分裂 → 每个等价类 = 一个最小 DFA 状态

实现简化: 实际编译器通常手写 Lexer (递归下降) 或用工具 (lex/flex)
"""

class NFA:
    """非确定性有限自动机"""
    def __init__(self):
        self.states = set()
        self.start = 0
        self.accept = set()
        self.transitions = {}  # (state, symbol) → set of states
        self.epsilon = {}      # state → set of states (ε-transitions)

    def add_state(self):
        sid = len(self.states)
        self.states.add(sid)
        return sid

    def add_transition(self, src, symbol, dst):
        self.transitions.setdefault((src, symbol), set()).add(dst)

    def add_epsilon(self, src, dst):
        self.epsilon.setdefault(src, set()).add(dst)

    def epsilon_closure(self, states):
        """计算 ε-closure (BFS)"""
        result = set(states)
        stack = list(states)
        while stack:
            s = stack.pop()
            for t in self.epsilon.get(s, set()):
                if t not in result:
                    result.add(t)
                    stack.append(t)
        return frozenset(result)

class DFA:
    """确定性有限自动机"""
    def __init__(self):
        self.start = frozenset()
        self.accept = set()
        self.transitions = {}  # (frozenset, symbol) → frozenset

def nfa_to_dfa(nfa, alphabet):
    """子集构造: NFA → DFA"""
    dfa = DFA()
    start_set = nfa.epsilon_closure({nfa.start})
    dfa.start = start_set

    worklist = [start_set]
    seen = {start_set}

    while worklist:
        T = worklist.pop()
        for symbol in alphabet:
            # move(T, symbol)
            move_set = set()
            for s in T:
                for t in nfa.transitions.get((s, symbol), set()):
                    move_set.add(t)
            # ε-closure(move(T, symbol))
            U = nfa.epsilon_closure(move_set)

            if U:
                dfa.transitions[(T, symbol)] = U
                if U not in seen:
                    seen.add(U)
                    worklist.append(U)
                # 如果 U 包含任何 NFA accept 状态 → DFA accept
                if any(s in nfa.accept for s in U):
                    dfa.accept.add(U)

    return dfa

def demo_regex_to_nfa():
    """演示: 正则 a(b|c)* → NFA"""
    nfa = NFA()

    # 手工构造 NFA for a(b|c)*
    s0 = nfa.add_state()
    nfa.start = s0
    # a: s0 → s1
    s1 = nfa.add_state()
    nfa.add_transition(s0, 'a', s1)

    # (b|c)*: 循环
    s2 = nfa.add_state()  # before loop
    nfa.add_epsilon(s1, s2)
    s3 = nfa.add_state()
    nfa.add_transition(s2, 'b', s3)
    s4 = nfa.add_state()
    nfa.add_transition(s2, 'c', s4)
    nfa.add_epsilon(s3, s2)  # 回到 s2
    nfa.add_epsilon(s4, s2)

    s5 = nfa.add_state()
    nfa.add_epsilon(s1, s5)  # skip loop
    nfa.add_epsilon(s2, s5)
    nfa.accept.add(s5)

    return nfa

def main():
    print("=" * 48)
    print("  Regex → NFA → DFA")
    print("=" * 48 + "\n")

    nfa = demo_regex_to_nfa()
    print(f"[NFA for a(b|c)*]")
    print(f"  States: {len(nfa.states)}, "
          f"Start: {nfa.start}, Accept: {nfa.accept}")

    # 子集构造
    dfa = nfa_to_dfa(nfa, ['a', 'b', 'c'])
    print(f"\n[DFA after Subset Construction]")
    print(f"  DFA States: {len(dfa.transitions)//3 + 1}")
    print(f"  Accept States: {len(dfa.accept)}")

    print("\n[实际应用]")
    print("  lex/flex:    .l 文件 → C 词法分析器 (DFA)")
    print("  re2c:        正则 → 内联 C 代码 (极致性能)")
    print("  Python re:   基于回溯的 NFA 模拟 (非 DFA)")

if __name__ == "__main__":
    main()
