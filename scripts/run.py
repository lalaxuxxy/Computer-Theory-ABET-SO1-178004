#!/usr/bin/env python3
"""CLI script to execute a Three-Address Code (.tac) file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.runtime import TACRuntimeError, run_tac


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Execute a Mini-Lang Three-Address Code (.tac) file."
    )
    parser.add_argument("tac_file", help="Path to the .tac file to execute")
    args = parser.parse_args()

    tac_path = Path(args.tac_file)
    if not tac_path.is_file():
        print(f"Error: TAC file not found: {tac_path}", file=sys.stderr)
        return 1

    tac_source = tac_path.read_text(encoding="utf-8")
    try:
        run_tac(tac_source, emit_stdout=True)
    except TACRuntimeError as exc:
        print(f"[RuntimeError] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
