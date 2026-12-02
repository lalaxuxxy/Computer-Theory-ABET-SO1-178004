"""Three-Address Code (TAC) generator for Mini-Lang.

Translates a semantically validated Program AST into a sequence of
human-readable TAC instructions using temporaries (t1, t2, ...),
labels (L1, L2, ...), conditional/unconditional jumps, and short-circuit
boolean evaluation.
"""

from __future__ import annotations

from typing import Dict, List

from src.parser.ast_nodes import (
    Assign,
    BinaryOp,
    Block,
    BoolLiteral,
    Expr,
    IfStmt,
    IntLiteral,
    PrintStmt,
    Program,
    Stmt,
    UnaryOp,
    VarDecl,
    VarRef,
    WhileStmt,
)


class TACGenerator:
    """Generates Three-Address Code (TAC) from a validated Mini-Lang AST."""

    def __init__(self) -> None:
        self.instructions: List[str] = []
        self.temp_counter = 0
        self.label_counter = 0
        self.scope_stack: List[Dict[str, str]] = [{}]
        self.used_ir_names: Dict[str, int] = {}

    def new_temp(self) -> str:
        """Allocate a fresh temporary variable name (t1, t2, ...)."""
        self.temp_counter += 1
        return f"t{self.temp_counter}"

    def new_label(self) -> str:
        """Allocate a fresh control-flow label (L1, L2, ...)."""
        self.label_counter += 1
        return f"L{self.label_counter}"

    def emit(self, instruction: str) -> None:
        """Append a TAC instruction line."""
        self.instructions.append(instruction)

    def _enter_scope(self) -> None:
        self.scope_stack.append({})

    def _exit_scope(self) -> None:
        if len(self.scope_stack) > 1:
            self.scope_stack.pop()

    def _declare_var(self, name: str) -> str:
        """Map a declared source variable to a unique IR variable name."""
        count = self.used_ir_names.get(name, 0)
        ir_name = name if count == 0 else f"{name}_{count}"
        self.used_ir_names[name] = count + 1
        self.scope_stack[-1][name] = ir_name
        return ir_name

    def _resolve_var(self, name: str) -> str:
        """Resolve a source variable name to its active IR variable name."""
        for scope in reversed(self.scope_stack):
            if name in scope:
                return scope[name]
        return name

    def generate(self, program: Program) -> List[str]:
        """Generate TAC instructions for the entire Program AST."""
        for stmt in program.statements:
            self._gen_stmt(stmt)
        return self.instructions

    def _gen_stmt(self, stmt: Stmt) -> None:
        if isinstance(stmt, Block):
            self._enter_scope()
            try:
                for inner in stmt.statements:
                    self._gen_stmt(inner)
            finally:
                self._exit_scope()
        elif isinstance(stmt, VarDecl):
            ir_name = self._declare_var(stmt.name)
            if stmt.initializer is not None:
                val = self._gen_expr(stmt.initializer)
                self.emit(f"{ir_name} := {val}")
            else:
                default_val = "0" if stmt.var_type == "int" else "false"
                self.emit(f"{ir_name} := {default_val}")
        elif isinstance(stmt, Assign):
            ir_name = self._resolve_var(stmt.name)
            val = self._gen_expr(stmt.value)
            self.emit(f"{ir_name} := {val}")
        elif isinstance(stmt, IfStmt):
            cond = self._gen_expr(stmt.condition)
            if stmt.else_branch is None:
                l_end = self.new_label()
                self.emit(f"ifFalse {cond} goto {l_end}")
                self._gen_stmt(stmt.then_branch)
                self.emit(f"{l_end}:")
            else:
                l_else = self.new_label()
                l_end = self.new_label()
                self.emit(f"ifFalse {cond} goto {l_else}")
                self._gen_stmt(stmt.then_branch)
                self.emit(f"goto {l_end}")
                self.emit(f"{l_else}:")
                self._gen_stmt(stmt.else_branch)
                self.emit(f"{l_end}:")
        elif isinstance(stmt, WhileStmt):
            l_start = self.new_label()
            l_end = self.new_label()
            self.emit(f"{l_start}:")
            cond = self._gen_expr(stmt.condition)
            self.emit(f"ifFalse {cond} goto {l_end}")
            self._gen_stmt(stmt.body)
            self.emit(f"goto {l_start}")
            self.emit(f"{l_end}:")
        elif isinstance(stmt, PrintStmt):
            val = self._gen_expr(stmt.expr)
            self.emit(f"print {val}")
        else:
            raise TypeError(f"Unsupported statement node: {type(stmt).__name__}")

    def _gen_expr(self, expr: Expr) -> str:
        if isinstance(expr, IntLiteral):
            return str(expr.value)
        if isinstance(expr, BoolLiteral):
            return "true" if expr.value else "false"
        if isinstance(expr, VarRef):
            return self._resolve_var(expr.name)
        if isinstance(expr, UnaryOp):
            operand = self._gen_expr(expr.operand)
            temp = self.new_temp()
            self.emit(f"{temp} := {expr.op}{operand}")
            return temp
        if isinstance(expr, BinaryOp):
            if expr.op == "&&":
                return self._gen_short_circuit_and(expr)
            if expr.op == "||":
                return self._gen_short_circuit_or(expr)
            left = self._gen_expr(expr.left)
            right = self._gen_expr(expr.right)
            temp = self.new_temp()
            self.emit(f"{temp} := {left} {expr.op} {right}")
            return temp
        raise TypeError(f"Unsupported expression node: {type(expr).__name__}")

    def _gen_short_circuit_and(self, expr: BinaryOp) -> str:
        res = self.new_temp()
        l_end = self.new_label()
        self.emit(f"{res} := false")
        left = self._gen_expr(expr.left)
        self.emit(f"ifFalse {left} goto {l_end}")
        right = self._gen_expr(expr.right)
        self.emit(f"{res} := {right}")
        self.emit(f"{l_end}:")
        return res

    def _gen_short_circuit_or(self, expr: BinaryOp) -> str:
        res = self.new_temp()
        l_end = self.new_label()
        self.emit(f"{res} := true")
        left = self._gen_expr(expr.left)
        self.emit(f"if {left} goto {l_end}")
        right = self._gen_expr(expr.right)
        self.emit(f"{res} := {right}")
        self.emit(f"{l_end}:")
        return res


def generate_tac(program: Program) -> List[str]:
    """Convenience function to generate TAC lines for a validated Program AST."""
    return TACGenerator().generate(program)
