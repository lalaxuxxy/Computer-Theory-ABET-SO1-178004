"""Three-Address Code (TAC) interpreter for Mini-Lang.

Executes .tac programs instruction by instruction, maintaining a variable/temporary
environment, resolving control-flow labels, and capturing/printing output.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Union

Value = Union[int, bool]

LABEL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):$")
GOTO_RE = re.compile(r"^goto\s+([A-Za-z_][A-Za-z0-9_]*)$")
IF_GOTO_RE = re.compile(r"^if\s+(\S+)\s+goto\s+([A-Za-z_][A-Za-z0-9_]*)$")
IFFALSE_GOTO_RE = re.compile(r"^ifFalse\s+(\S+)\s+goto\s+([A-Za-z_][A-Za-z0-9_]*)$")
PRINT_RE = re.compile(r"^print\s+(\S+)$")
BINARY_RE = re.compile(
    r"^([A-Za-z_][A-Za-z0-9_]*)\s*:=\s*(\S+)\s+(\+|\-|\*|/|<=|>=|==|!=|<|>)\s+(\S+)$"
)
UNARY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:=\s*(!|-)(\S+)$")
ASSIGN_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:=\s*(\S+)$")


class TACRuntimeError(Exception):
    """Raised when the TAC interpreter encounters an invalid instruction or runtime error."""


class TACInterpreter:
    """Executes a list of Three-Address Code (TAC) lines."""

    def __init__(self, max_steps: int = 1_000_000) -> None:
        self.env: Dict[str, Value] = {}
        self.outputs: List[str] = []
        self.max_steps = max_steps

    def _eval_operand(self, token: str, line_no: int) -> Value:
        if token == "true":
            return True
        if token == "false":
            return False
        if re.fullmatch(r"-?[0-9]+", token):
            return int(token)
        if token in self.env:
            return self.env[token]
        raise TACRuntimeError(
            f"TAC line {line_no}: undefined variable or temporary '{token}'"
        )

    @staticmethod
    def _format_value(val: Value) -> str:
        if isinstance(val, bool):
            return "true" if val else "false"
        return str(val)

    def execute(self, lines: List[str], emit_stdout: bool = True) -> List[str]:
        """Execute TAC lines and return the list of printed output lines."""
        program: List[tuple[int, str]] = []
        labels: Dict[str, int] = {}

        for idx, raw in enumerate(lines, start=1):
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            label_match = LABEL_RE.match(stripped)
            if label_match:
                label_name = label_match.group(1)
                if label_name in labels:
                    raise TACRuntimeError(
                        f"TAC line {idx}: duplicate label '{label_name}'"
                    )
                labels[label_name] = len(program)
            program.append((idx, stripped))

        pc = 0
        steps = 0
        while pc < len(program):
            steps += 1
            if steps > self.max_steps:
                raise TACRuntimeError(
                    f"Execution exceeded maximum step limit ({self.max_steps}); "
                    "possible infinite loop"
                )

            line_no, instr = program[pc]

            if LABEL_RE.match(instr):
                pc += 1
                continue

            if m := GOTO_RE.match(instr):
                target = m.group(1)
                if target not in labels:
                    raise TACRuntimeError(f"TAC line {line_no}: unknown label '{target}'")
                pc = labels[target]
                continue

            if m := IF_GOTO_RE.match(instr):
                cond_val = self._eval_operand(m.group(1), line_no)
                target = m.group(2)
                if target not in labels:
                    raise TACRuntimeError(f"TAC line {line_no}: unknown label '{target}'")
                pc = labels[target] if bool(cond_val) else pc + 1
                continue

            if m := IFFALSE_GOTO_RE.match(instr):
                cond_val = self._eval_operand(m.group(1), line_no)
                target = m.group(2)
                if target not in labels:
                    raise TACRuntimeError(f"TAC line {line_no}: unknown label '{target}'")
                pc = labels[target] if not bool(cond_val) else pc + 1
                continue

            if m := PRINT_RE.match(instr):
                val = self._eval_operand(m.group(1), line_no)
                formatted = self._format_value(val)
                self.outputs.append(formatted)
                if emit_stdout:
                    print(formatted)
                pc += 1
                continue

            if m := BINARY_RE.match(instr):
                dest, left_tok, op, right_tok = m.groups()
                left = self._eval_operand(left_tok, line_no)
                right = self._eval_operand(right_tok, line_no)
                self.env[dest] = self._apply_binary(op, left, right, line_no)
                pc += 1
                continue

            if m := UNARY_RE.match(instr):
                dest, op, operand_tok = m.groups()
                val = self._eval_operand(operand_tok, line_no)
                if op == "!":
                    self.env[dest] = not bool(val)
                elif op == "-":
                    self.env[dest] = -int(val)
                pc += 1
                continue

            if m := ASSIGN_RE.match(instr):
                dest, src_tok = m.groups()
                self.env[dest] = self._eval_operand(src_tok, line_no)
                pc += 1
                continue

            raise TACRuntimeError(f"TAC line {line_no}: unrecognized instruction '{instr}'")

        return self.outputs

    @staticmethod
    def _apply_binary(op: str, left: Value, right: Value, line_no: int) -> Value:
        if op == "+":
            return int(left) + int(right)
        if op == "-":
            return int(left) - int(right)
        if op == "*":
            return int(left) * int(right)
        if op == "/":
            r = int(right)
            if r == 0:
                raise TACRuntimeError(f"TAC line {line_no}: division by zero")
            # Truncate toward zero (standard integer division semantics)
            return int(int(left) / r)
        if op == "<":
            return int(left) < int(right)
        if op == "<=":
            return int(left) <= int(right)
        if op == ">":
            return int(left) > int(right)
        if op == ">=":
            return int(left) >= int(right)
        if op == "==":
            return type(left) is type(right) and left == right
        if op == "!=":
            return not (type(left) is type(right) and left == right)
        raise TACRuntimeError(f"TAC line {line_no}: unsupported operator '{op}'")


def run_tac(tac_source: str, emit_stdout: bool = True) -> List[str]:
    """Execute a TAC program string and return its printed output lines."""
    interpreter = TACInterpreter()
    return interpreter.execute(tac_source.splitlines(), emit_stdout=emit_stdout)
