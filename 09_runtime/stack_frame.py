"""
运行时 — 栈帧 & 调用约定

函数调用 = 编译器最复杂的"胶水"代码

栈帧 (Stack Frame / Activation Record):
    高地址 ┌──────────────┐
          │ 参数 n       │ ← caller 推送
          │ ...           │
          │ 参数 1        │
          ├──────────────┤
          │ 返回地址      │ ← CALL 指令自动推送
          ├──────────────┤
          │ 旧 EBP/RBP   │ ← callee 保存
          ├──────────────┤
          │ 局部变量      │ ← callee 分配
          │ ...           │
          │ 临时/溢出     │
    低地址 ├──────────────┤
          │ [red zone]   │ ← x86-64: 128B below RSP
          └──────────────┘

调用约定 (Calling Convention):
    cdecl (x86 32-bit):
        参数从右到左压栈, caller 清理
    stdcall (Windows):
        参数从右到左压栈, callee 清理
    System V AMD64 (Linux x86-64):
        前 6 个整数参数: RDI, RSI, RDX, RCX, R8, R9
        前 8 个浮点参数: XMM0-XMM7
        返回值: RAX (整数), XMM0 (浮点)
        栈对齐: 16 字节 (CALL 前)
    Microsoft x64 (Windows):
        前 4 个参数: RCX, RDX, R8, R9
        32 字节 shadow space (callee 可用)

prologue / epilogue:
    push rbp           ; 保存 frame pointer
    mov rbp, rsp       ; 新 frame
    sub rsp, 0x20      ; 分配局部变量
    ...
    mov rsp, rbp       ; 恢复栈
    pop rbp            ; 恢复 frame pointer
    ret                ; 返回
"""

class StackFrame:
    """虚拟栈帧 (解释器用)"""
    def __init__(self, func_name, parent=None):
        self.func = func_name
        self.parent = parent
        self.vars = {}
        self.return_addr = None
        self.return_value = None

class Runtime:
    """简单运行时"""
    def __init__(self):
        self.stack = []           # 栈帧链
        self.globals = {}         # 全局变量
        self.current_frame = None

    def push_frame(self, name):
        frame = StackFrame(name, self.current_frame)
        self.stack.append(frame)
        self.current_frame = frame
        print(f"  push frame: {name} (depth={len(self.stack)})")

    def pop_frame(self):
        if self.stack:
            frame = self.stack.pop()
            self.current_frame = self.stack[-1] if self.stack else None
            print(f"  pop frame: {frame.func} → {frame.return_value}")

    def call(self, name, args):
        print(f"\n[Call {name}({args})]")
        self.push_frame(name)
        # 参数绑定
        self.current_frame.vars["args"] = args
        # 模拟执行 (简化: 直接返回)
        result = len(args) * 10  # dummy
        self.current_frame.return_value = result
        print(f"  executing {name}... → {result}")
        self.pop_frame()
        return result

def demo_calling_convention():
    print("[x86-64 System V 调用约定]")
    print(f"  参数: {'寄存器':10} {'类型':10}")
    print(f"  {'1':10} {'RDI':10} {'整数/指针':10}")
    print(f"  {'2':10} {'RSI':10} {'整数':10}")
    print(f"  {'3':10} {'RDX':10} {'整数':10}")
    print(f"  {'4':10} {'RCX':10} {'整数':10}")
    print(f"  {'5-6':10} {'R8, R9':10} {'整数':10}")
    print(f"  {'7+':10} {'栈':10} {'从右到左压栈':10}")
    print(f"  浮点1-8: XMM0-XMM7")

def main():
    print("=" * 48)
    print("  栈帧 & 调用约定")
    print("=" * 48 + "\n")

    rt = Runtime()
    rt.call("factorial", [5])
    rt.call("sum", [1, 2, 3])

    demo_calling_convention()

    print(f"\n[栈帧布局 — C代码对应]")
    print(f"  int x;         // 局部变量 → [rbp-4]")
    print(f"  int arr[10];   // 局部数组 → [rbp-44]")
    print(f"  return x;       // → mov eax, [rbp-4]; ret")

if __name__ == "__main__":
    main()
