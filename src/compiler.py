"""End-to-end compiler driver for Mini-Lang.

Orchestrates: Source -> Lexer -> Parser -> Semantic Analyzer -> TAC Generator.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from src.ir import generate_tac
from src.lexer import Token, tokenize
from src.parser import Program, parse
from src.semantics import SymbolTable, analyze


@dataclass
class CompilationResult:
    """Artifacts produced by compiling a Mini-Lang source program."""

    tokens: List[Token]
    ast: Program
    symbol_table: SymbolTable
    tac_lines: List[str]

    @property
    def tac_text(self) -> str:
        """Return TAC instructions joined as a newline-terminated string."""
        if not self.tac_lines:
            return ""
        return "\n".join(self.tac_lines) + "\n"


def compile_source(source: str) -> CompilationResult:
    """Run all compiler front-end and IR generation stages on Mini-Lang source."""
    tokens = tokenize(source)
    ast = parse(tokens)
    symtab = analyze(ast)
    tac_lines = generate_tac(ast)
    return CompilationResult(
        tokens=tokens,
        ast=ast,
        symbol_table=symtab,
        tac_lines=tac_lines,
    )
