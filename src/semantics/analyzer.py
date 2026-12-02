"""Semantic analyzer and scoped symbol table for Mini-Lang.

Validates:
- Declarations before use
- No duplicate identifiers within the same lexical scope
- Type consistency in declarations, assignments, and expressions
- Boolean conditions in if/while statements
- Operator arity and operand type correctness
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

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


class SemanticError(Exception):
    """Raised when a Mini-Lang program violates static semantic rules."""

    def __init__(self, message: str, line: int, column: int) -> None:
        self.line = line
        self.column = column
        super().__init__(f"[SemanticError] Line {line}, Column {column}: {message}")


@dataclass
class Symbol:
    """Symbol table entry representing a declared variable."""

    name: str
    var_type: str  # "int" or "bool"
    line: int
    column: int


class SymbolTable:
    """Lexically scoped symbol table backed by a stack of scope dictionaries."""

    def __init__(self) -> None:
        self.scopes: List[Dict[str, Symbol]] = [{}]

    def enter_scope(self) -> None:
        """Push a new nested lexical scope."""
        self.scopes.append({})

    def exit_scope(self) -> None:
        """Pop the current lexical scope."""
        if len(self.scopes) > 1:
            self.scopes.pop()

    def declare(self, name: str, var_type: str, line: int, column: int) -> Symbol:
        """Declare a symbol in the current scope, rejecting duplicates."""
        current = self.scopes[-1]
        if name in current:
            prev = current[name]
            raise SemanticError(
                f"Duplicate declaration of '{name}' in the same scope "
                f"(previously declared at line {prev.line}, column {prev.column})",
                line,
                column,
            )
        sym = Symbol(name=name, var_type=var_type, line=line, column=column)
        current[name] = sym
        return sym

    def lookup(self, name: str) -> Optional[Symbol]:
        """Search for a symbol from innermost to outermost scope."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None


class SemanticAnalyzer:
    """AST visitor that performs type checking and scope validation."""

    def __init__(self) -> None:
        self.symtab = SymbolTable()

    def analyze(self, program: Program) -> SymbolTable:
        """Validate all statements in the program AST."""
        for stmt in program.statements:
            self._visit_stmt(stmt)
        return self.symtab

    def _visit_stmt(self, stmt: Stmt) -> None:
        if isinstance(stmt, Block):
            self.symtab.enter_scope()
            try:
                for inner in stmt.statements:
                    self._visit_stmt(inner)
            finally:
                self.symtab.exit_scope()
        elif isinstance(stmt, VarDecl):
            if stmt.initializer is not None:
                init_type = self._visit_expr(stmt.initializer)
                if init_type != stmt.var_type:
                    raise SemanticError(
                        f"Type mismatch in initialization of '{stmt.name}': "
                        f"expected '{stmt.var_type}', got '{init_type}'",
                        stmt.line,
                        stmt.column,
                    )
            self.symtab.declare(stmt.name, stmt.var_type, stmt.line, stmt.column)
        elif isinstance(stmt, Assign):
            sym = self.symtab.lookup(stmt.name)
            if sym is None:
                raise SemanticError(
                    f"Variable '{stmt.name}' used before declaration",
                    stmt.line,
                    stmt.column,
                )
            val_type = self._visit_expr(stmt.value)
            if val_type != sym.var_type:
                raise SemanticError(
                    f"Type mismatch in assignment to '{stmt.name}': "
                    f"expected '{sym.var_type}', got '{val_type}'",
                    stmt.line,
                    stmt.column,
                )
        elif isinstance(stmt, IfStmt):
            cond_type = self._visit_expr(stmt.condition)
            if cond_type != "bool":
                raise SemanticError(
                    f"Condition in 'if' statement must be 'bool', got '{cond_type}'",
                    stmt.condition.line,
                    stmt.condition.column,
                )
            self._visit_stmt(stmt.then_branch)
            if stmt.else_branch is not None:
                self._visit_stmt(stmt.else_branch)
        elif isinstance(stmt, WhileStmt):
            cond_type = self._visit_expr(stmt.condition)
            if cond_type != "bool":
                raise SemanticError(
                    f"Condition in 'while' loop must be 'bool', got '{cond_type}'",
                    stmt.condition.line,
                    stmt.condition.column,
                )
            self._visit_stmt(stmt.body)
        elif isinstance(stmt, PrintStmt):
            self._visit_expr(stmt.expr)
        else:
            raise TypeError(f"Unsupported statement node: {type(stmt).__name__}")

    def _visit_expr(self, expr: Expr) -> str:
        if isinstance(expr, IntLiteral):
            return "int"
        if isinstance(expr, BoolLiteral):
            return "bool"
        if isinstance(expr, VarRef):
            sym = self.symtab.lookup(expr.name)
            if sym is None:
                raise SemanticError(
                    f"Undeclared identifier '{expr.name}'",
                    expr.line,
                    expr.column,
                )
            return sym.var_type
        if isinstance(expr, UnaryOp):
            operand_type = self._visit_expr(expr.operand)
            if expr.op == "!":
                if operand_type != "bool":
                    raise SemanticError(
                        f"Unary operator '!' requires 'bool' operand, got '{operand_type}'",
                        expr.line,
                        expr.column,
                    )
                return "bool"
            if expr.op == "-":
                if operand_type != "int":
                    raise SemanticError(
                        f"Unary operator '-' requires 'int' operand, got '{operand_type}'",
                        expr.line,
                        expr.column,
                    )
                return "int"
            raise SemanticError(f"Unknown unary operator '{expr.op}'", expr.line, expr.column)
        if isinstance(expr, BinaryOp):
            left_type = self._visit_expr(expr.left)
            right_type = self._visit_expr(expr.right)
            if expr.op in ("+", "-", "*", "/"):
                if left_type != "int" or right_type != "int":
                    raise SemanticError(
                        f"Arithmetic operator '{expr.op}' requires ('int', 'int'), "
                        f"got ('{left_type}', '{right_type}')",
                        expr.line,
                        expr.column,
                    )
                return "int"
            if expr.op in ("<", "<=", ">", ">="):
                if left_type != "int" or right_type != "int":
                    raise SemanticError(
                        f"Relational operator '{expr.op}' requires ('int', 'int'), "
                        f"got ('{left_type}', '{right_type}')",
                        expr.line,
                        expr.column,
                    )
                return "bool"
            if expr.op in ("==", "!="):
                if left_type != right_type:
                    raise SemanticError(
                        f"Equality operator '{expr.op}' requires matching operand types, "
                        f"got ('{left_type}', '{right_type}')",
                        expr.line,
                        expr.column,
                    )
                return "bool"
            if expr.op in ("&&", "||"):
                if left_type != "bool" or right_type != "bool":
                    raise SemanticError(
                        f"Logical operator '{expr.op}' requires ('bool', 'bool'), "
                        f"got ('{left_type}', '{right_type}')",
                        expr.line,
                        expr.column,
                    )
                return "bool"
            raise SemanticError(f"Unknown binary operator '{expr.op}'", expr.line, expr.column)
        raise TypeError(f"Unsupported expression node: {type(expr).__name__}")


def analyze(program: Program) -> SymbolTable:
    """Convenience function to run semantic analysis on a Program AST."""
    return SemanticAnalyzer().analyze(program)
