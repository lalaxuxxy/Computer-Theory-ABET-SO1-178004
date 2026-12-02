"""Abstract Syntax Tree (AST) node definitions for Mini-Lang."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


class Expr:
    """Base class for all expression AST nodes."""

    line: int
    column: int


class Stmt:
    """Base class for all statement AST nodes."""

    line: int
    column: int


@dataclass
class Program:
    """Root AST node representing a complete Mini-Lang program."""

    statements: List[Stmt] = field(default_factory=list)


@dataclass
class Block(Stmt):
    """A brace-delimited block of statements: { stmt* }."""

    statements: List[Stmt]
    line: int
    column: int


@dataclass
class VarDecl(Stmt):
    """Variable declaration: int x; or int x = expr;"""

    var_type: str  # "int" or "bool"
    name: str
    initializer: Optional[Expr]
    line: int
    column: int


@dataclass
class Assign(Stmt):
    """Variable assignment: x = expr;"""

    name: str
    value: Expr
    line: int
    column: int


@dataclass
class IfStmt(Stmt):
    """Conditional statement: if (cond) { ... } [else { ... }]"""

    condition: Expr
    then_branch: Block
    else_branch: Optional[Block]
    line: int
    column: int


@dataclass
class WhileStmt(Stmt):
    """Loop statement: while (cond) { ... }"""

    condition: Expr
    body: Block
    line: int
    column: int


@dataclass
class PrintStmt(Stmt):
    """Print statement: print(expr);"""

    expr: Expr
    line: int
    column: int


@dataclass
class BinaryOp(Expr):
    """Binary operation: left op right."""

    op: str
    left: Expr
    right: Expr
    line: int
    column: int


@dataclass
class UnaryOp(Expr):
    """Unary operation: !expr or -expr."""

    op: str
    operand: Expr
    line: int
    column: int


@dataclass
class IntLiteral(Expr):
    """Integer literal node."""

    value: int
    line: int
    column: int


@dataclass
class BoolLiteral(Expr):
    """Boolean literal node (true / false)."""

    value: bool
    line: int
    column: int


@dataclass
class VarRef(Expr):
    """Variable reference in an expression."""

    name: str
    line: int
    column: int
