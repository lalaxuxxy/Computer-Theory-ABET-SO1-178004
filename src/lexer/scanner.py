"""Lexical analyzer (scanner) for Mini-Lang.

Produces a stream of Token objects with 1-based line and column metadata,
handles whitespace and single-line (//) or multi-line (/* ... */) comments,
and raises LexerError on invalid characters or unterminated comments.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

KEYWORDS = {
    "int": "INT",
    "bool": "BOOL",
    "true": "TRUE",
    "false": "FALSE",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "print": "PRINT",
}

TOKEN_SPECS = [
    ("COMMENT_LINE", r"//[^\n]*"),
    ("COMMENT_BLOCK_START", r"/\*"),
    ("NEWLINE", r"\n"),
    ("WHITESPACE", r"[ \t\r]+"),
    ("LE", r"<="),
    ("GE", r">="),
    ("EQ", r"=="),
    ("NE", r"!="),
    ("AND", r"&&"),
    ("OR", r"\|\|"),
    ("LT", r"<"),
    ("GT", r">"),
    ("ASSIGN", r"="),
    ("NOT", r"!"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("STAR", r"\*"),
    ("SLASH", r"/"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("COMMA", r","),
    ("SEMICOLON", r";"),
    ("INT_LIT", r"[0-9]+"),
    ("ID", r"[a-zA-Z_][a-zA-Z0-9_]*"),
]

MASTER_REGEX = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPECS)
)


@dataclass(frozen=True)
class Token:
    """Represents a single lexical token with source location."""

    kind: str
    value: str
    line: int
    column: int

    def __repr__(self) -> str:
        return f"Token({self.kind!r}, {self.value!r}, line={self.line}, col={self.column})"


class LexerError(Exception):
    """Raised when the scanner encounters an invalid character or unterminated comment."""

    def __init__(self, message: str, line: int, column: int) -> None:
        self.line = line
        self.column = column
        super().__init__(f"[LexerError] Line {line}, Column {column}: {message}")


def tokenize(source: str) -> List[Token]:
    """Scan Mini-Lang source code into a list of Tokens ending with EOF."""
    tokens: List[Token] = []
    pos = 0
    line = 1
    line_start = 0
    length = len(source)

    while pos < length:
        match = MASTER_REGEX.match(source, pos)
        if not match:
            col = pos - line_start + 1
            bad_char = source[pos]
            raise LexerError(f"Unexpected character {bad_char!r}", line, col)

        kind = match.lastgroup
        value = match.group()
        col = pos - line_start + 1

        if kind == "NEWLINE":
            line += 1
            pos = match.end()
            line_start = pos
            continue

        if kind in ("WHITESPACE", "COMMENT_LINE"):
            pos = match.end()
            continue

        if kind == "COMMENT_BLOCK_START":
            end_idx = source.find("*/", match.end())
            if end_idx == -1:
                raise LexerError("Unterminated block comment '/*'", line, col)
            comment_body = source[pos : end_idx + 2]
            newlines = comment_body.count("\n")
            if newlines > 0:
                last_nl = comment_body.rfind("\n")
                line += newlines
                line_start = pos + last_nl + 1
            pos = end_idx + 2
            continue

        if kind == "ID":
            kind = KEYWORDS.get(value, "ID")

        tokens.append(Token(kind=kind, value=value, line=line, column=col))
        pos = match.end()

    eof_col = length - line_start + 1
    tokens.append(Token(kind="EOF", value="", line=line, column=eof_col))
    return tokens
