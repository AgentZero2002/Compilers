"""
JIT 编译基础 (Just-In-Time Compilation)

JIT = 在运行时将代码编译为机器码, 结合了解释器和AOT编译的优点。

编译策略对比:
    解释器:    AST → 立即执行                    (启动快, 峰值慢)
    AOT:       源码 → IR → 优化 → 机器码          (启动慢, 峰值快)
    JIT:       源码 → IR → 运行时编译 → 机器码    (启动中等, 峰值快)

JIT 层级 (JavaScript V8 为例):
    Ignition (解释器):  字节码 → 快速启动
    TurboFan (JIT):     热点代码 → 高度优化机器码
    去优化 (Deopt):      如果假设不成立 → 回退到解释器

Tracing JIT (跟踪 JIT):
    记录一条"热路径" (常见执行轨迹) → 只编译这条路径
    假设: 程序大部分时间在执行少数几条路径
    例: LuaJIT, PyPy, TraceMonkey (Firefox)

方法 JIT (Method JIT):
    整个函数编译 (Java HotSpot, .NET)
    更传统, 但"冷路径"也被编译了

PyPy 的 JIT:
    解释器 → 发现循环执行 1000+ 次 → Tracing JIT
    → 生成高度优化的机器码 (可达 C 性能!)
"""

import time
import dis

def fibonacci_py(n):
    """Python 版 Fibonacci — 被解释器执行"""
    if n <= 1: return n
    return fibonacci_py(n-1) + fibonacci_py(n-2)

def fibonacci_iter(n):
    """优化版 — 无递归, 更适合 JIT"""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

def demo_jit_concept():
    """JIT 概念演示"""
    print("[JIT 工作流程]")
    print("  1. 解释器执行代码")
    print("  2. 计数器: 此函数被调用了多少次?")
    print("  3. 热点检测: >10000次 → 标记为 'hot'")
    print("  4. 编译线程: 将热点函数编译为机器码")
    print("  5. 替换: 下次调用 → 直接跳转到编译好的机器码")

def demo_bytecode():
    """查看 Python 字节码 (解释器执行的内容)"""
    print("\n[Python 字节码 — fibonacci(5)]")
    code = fibonacci_iter.__code__
    print(f"  函数: {fibonacci_iter.__name__}")
    print(f"  局部变量: {code.co_varnames}")
    print(f"  字节码:")
    import dis
    dis.dis(fibonacci_iter)

def main():
    print("=" * 48)
    print("  JIT 编译基础")
    print("=" * 48 + "\n")
    demo_jit_concept()

    demo_bytecode()

    print(f"\n[JIT 性能对比 — 概念]")
    print(f"  Python (CPython): ~50M ops/s (解释)")
    print(f"  Python (PyPy):    ~500M ops/s (JIT)")
    print(f"  C (AOT):          ~5B ops/s (编译)")
    print(f"  JIT 可接近 C 的 50-70%!")

if __name__ == "__main__":
    main()
