"""
编译器各阶段概述 (Compiler Phases)

一个完整的编译器由以下阶段组成:

    Source Code
       │
       ▼
    ┌─────────────┐
    │ Lexer (词法) │  "int x = 42" → [INT, ID(x), ASSIGN, NUM(42), SEMI]
    └──────┬──────┘
           ▼
    ┌─────────────┐
    │ Parser (语法)│  Token流 → AST (Abstract Syntax Tree)
    └──────┬──────┘
           ▼
    ┌─────────────┐
    │ Semantic    │  类型检查、符号表、作用域分析
    └──────┬──────┘
           ▼
    ┌─────────────┐
    │ IR Gen      │  AST → 中间表示 (Three-Address Code, SSA)
    └──────┬──────┘
           ▼
    ┌─────────────┐
    │ Optimizer   │  常量折叠、死代码消除、内联...
    └──────┬──────┘
           ▼
    ┌─────────────┐
    │ Code Gen    │  IR → 目标机器码 (x86, ARM, ...)
    └──────┬──────┘
           ▼
       Machine Code

前端 vs 后端:
    前端 (语言相关): Lexer → Parser → Semantic → IR
    后端 (机器相关): Optimizer → Code Gen → Machine Code
    中间: IR = 前端和后端的桥梁

一遍 (Single-Pass) vs 多遍 (Multi-Pass):
    单遍: Pascal, C (早期) — 一次扫描完成, 更快但限制多
    多遍: 现代编译器 (GCC/LLVM) — 每遍做一件事, 模块化强

LLVM 架构:
    C/C++/Rust/... → Clang (前端) → LLVM IR → 优化遍 → 后端(x86/ARM/...) → 机器码
"""

from enum import Enum, auto

class TokenType(Enum):
    INT = auto(); FLOAT = auto(); ID = auto()
    PLUS = auto(); MINUS = auto(); STAR = auto(); SLASH = auto()
    ASSIGN = auto(); SEMI = auto(); LPAREN = auto(); RPAREN = auto()
    IF = auto(); ELSE = auto(); WHILE = auto(); RETURN = auto()
    NUM = auto(); EOF = auto()

class CompilerPhasesDemo:
    """演示编译器的各阶段"""

    def __init__(self):
        self.source = "int x = 42;"
        self.tokens = []
        self.ast = None

    def lex(self, source):
        """词法分析 (第2章)"""
        print(f"[Lexer]  '{source}'")
        # 简化模拟
        tokens = [
            (TokenType.INT, "int"),
            (TokenType.ID, "x"),
            (TokenType.ASSIGN, "="),
            (TokenType.NUM, "42"),
            (TokenType.SEMI, ";"),
        ]
        for t in tokens:
            print(f"    → {t[0].name:8} '{t[1]}'")
        return tokens

    def parse(self, tokens):
        """语法分析 (第3章)"""
        print(f"[Parser] {[t[1] for t in tokens]}")
        ast = {
            "type": "VarDecl",
            "var_type": "int",
            "name": "x",
            "init": {"type": "Literal", "value": 42}
        }
        print(f"    → AST: {ast}")
        return ast

    def semantic(self, ast):
        """语义分析"""
        print(f"[Semantic] type check...")
        print(f"    → VarDecl(int x = 42) OK")

    def codegen(self, ast):
        """代码生成 (简化为 pseudocode)"""
        code = ["MOV x, 42"]
        print(f"[CodeGen] {code}")

    def run_pipeline(self):
        tokens = self.lex(self.source)
        ast = self.parse(tokens)
        self.semantic(ast)
        self.codegen(ast)

def main():
    print("=" * 48)
    print("  编译器各阶段概述")
    print("=" * 48 + "\n")
    CompilerPhasesDemo().run_pipeline()
    print("\n[前端 vs 后端]")
    print("  前端(语言相关): Lex→Parse→Semantic→IR")
    print("  后端(机器相关): Opt→CodeGen→Machine")

if __name__ == "__main__":
    main()
