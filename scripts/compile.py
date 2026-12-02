#!/usr/bin/env python3
"""CLI script to compile a Mini-Lang (.src) file into Three-Address Code (.tac)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.compiler import compile_source
from src.lexer import LexerError
from src.parser import ParseError
from src.runtime import TACRuntimeError, run_tac
from src.semantics import SemanticError


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile a Mini-Lang (.src) program to Three-Address Code (.tac)."
    )
    parser.add_argument("input", help="Path to the input .src file")
    parser.add_argument(
        "-o", "--output", help="Path to the output .tac file (default: stdout)"
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Execute the generated TAC immediately after compilation",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 1

    source = input_path.read_text(encoding="utf-8")
    try:
        result = compile_source(source)
    except (LexerError, ParseError, SemanticError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(result.tac_text, encoding="utf-8")
    elif not args.run:
        print(result.tac_text, end="")

    if args.run:
        try:
            run_tac(result.tac_text, emit_stdout=True)
        except TACRuntimeError as exc:
            print(f"[RuntimeError] {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
