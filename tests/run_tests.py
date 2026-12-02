#!/usr/bin/env python3
"""Automated test suite for the Mini-Lang compiler and TAC interpreter.

Runs:
1. Unit tests for Lexer, Parser, SemanticAnalyzer, TACGenerator, and TACInterpreter.
2. End-to-end tests for all 14 .src programs in tests/basic, tests/control_flow,
   tests/errors, and tests/integration.
"""

from __future__ import annotations

import argparse
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.compiler import compile_source
from src.lexer import LexerError, tokenize
from src.parser import ParseError, parse
from src.runtime import TACRuntimeError, run_tac
from src.semantics import SemanticError, analyze


class TestUnitComponents(unittest.TestCase):
    """Unit tests for individual compiler stages."""

    def test_lexer_tracks_line_and_column_with_comments(self) -> None:
        src = "int x; // comment\n/* block\ncomment */\nx = 42;"
        tokens = tokenize(src)
        kinds = [t.kind for t in tokens]
        self.assertEqual(
            kinds,
            ["INT", "ID", "SEMICOLON", "ID", "ASSIGN", "INT_LIT", "SEMICOLON", "EOF"],
        )
        self.assertEqual((tokens[3].line, tokens[3].column), (4, 1))
        self.assertEqual((tokens[5].line, tokens[5].column), (4, 5))

    def test_lexer_unterminated_comment_raises(self) -> None:
        with self.assertRaises(LexerError) as ctx:
            tokenize("int x;\n/* unclosed")
        self.assertEqual(ctx.exception.line, 2)

    def test_parser_syntax_error_reports_location(self) -> None:
        tokens = tokenize("int x = ;\n")
        with self.assertRaises(ParseError) as ctx:
            parse(tokens)
        self.assertEqual(ctx.exception.line, 1)

    def test_semantic_scoped_shadowing_and_isolation(self) -> None:
        src = """
        int x = 1;
        if (true) {
            int x = 2;
            print(x);
        }
        print(x);
        """
        res = compile_source(src)
        out = run_tac(res.tac_text, emit_stdout=False)
        self.assertEqual(out, ["2", "1"])

    def test_runtime_division_by_zero_raises(self) -> None:
        res = compile_source("int x = 10 / 0; print(x);")
        with self.assertRaises(TACRuntimeError):
            run_tac(res.tac_text, emit_stdout=False)


class TestProgramSuite(unittest.TestCase):
    """End-to-end tests for the 14 Mini-Lang programs."""

    TESTS_DIR = Path(__file__).resolve().parent
    WRITE_TAC = False

    def _run_positive_case(self, rel_path: str) -> None:
        src_path = self.TESTS_DIR / rel_path
        out_path = src_path.with_suffix(".out")
        tac_path = src_path.with_suffix(".tac")

        source = src_path.read_text(encoding="utf-8")
        expected_out = out_path.read_text(encoding="utf-8").splitlines()

        result = compile_source(source)
        if self.WRITE_TAC:
            tac_path.write_text(result.tac_text, encoding="utf-8")
        elif tac_path.is_file():
            self.assertEqual(
                result.tac_text,
                tac_path.read_text(encoding="utf-8"),
                f"Generated TAC mismatch for {rel_path}",
            )

        actual_out = run_tac(result.tac_text, emit_stdout=False)
        self.assertEqual(
            actual_out,
            expected_out,
            f"Runtime output mismatch for {rel_path}",
        )

    def _run_error_case(self, rel_path: str) -> None:
        src_path = self.TESTS_DIR / rel_path
        err_path = src_path.with_suffix(".err")
        source = src_path.read_text(encoding="utf-8")
        expected_fragments = [
            line.strip()
            for line in err_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

        with self.assertRaises((LexerError, ParseError, SemanticError)) as ctx:
            compile_source(source)
        msg = str(ctx.exception)
        for fragment in expected_fragments:
            self.assertIn(fragment, msg, f"Expected '{fragment}' in '{msg}'")

    def test_01_decl_assign(self) -> None:
        self._run_positive_case("basic/01_decl_assign.src")

    def test_02_arithmetic_precedence(self) -> None:
        self._run_positive_case("basic/02_arithmetic_precedence.src")

    def test_03_boolean_logic(self) -> None:
        self._run_positive_case("basic/03_boolean_logic.src")

    def test_04_relational_ops(self) -> None:
        self._run_positive_case("basic/04_relational_ops.src")

    def test_05_if_else(self) -> None:
        self._run_positive_case("control_flow/05_if_else.src")

    def test_06_nested_if(self) -> None:
        self._run_positive_case("control_flow/06_nested_if.src")

    def test_07_while_loop(self) -> None:
        self._run_positive_case("control_flow/07_while_loop.src")

    def test_08_while_nested_if(self) -> None:
        self._run_positive_case("control_flow/08_while_nested_if.src")

    def test_09_undeclared_var(self) -> None:
        self._run_error_case("errors/09_undeclared_var.src")

    def test_10_type_mismatch(self) -> None:
        self._run_error_case("errors/10_type_mismatch.src")

    def test_11_non_bool_condition(self) -> None:
        self._run_error_case("errors/11_non_bool_condition.src")

    def test_12_duplicate_decl(self) -> None:
        self._run_error_case("errors/12_duplicate_decl.src")

    def test_13_factorial(self) -> None:
        self._run_positive_case("integration/13_factorial.src")

    def test_14_fibonacci_and_gcd(self) -> None:
        self._run_positive_case("integration/14_fibonacci_and_gcd.src")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Mini-Lang compiler tests.")
    parser.add_argument(
        "--write-tac",
        action="store_true",
        help="Write/update expected .tac files for positive test cases",
    )
    args, remaining = parser.parse_known_args()
    TestProgramSuite.WRITE_TAC = args.write_tac

    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
