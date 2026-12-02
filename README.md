# Mini-Lang Compiler & Three-Address Code (TAC) Runtime

**Course:** Theory of Computation (`O26-LIS3042-1 TEORÍA DE LA COMPUTACIÓN`) — ABET Student Outcome 1 (SO1)  
**Author / Sole Contributor:** Camila Garcia Alvarez (ID: `178004`)  
**Repository:** [Computer-Theory-ABET-SO1-178004](https://github.com/lalaxuxxy/Computer-Theory-ABET-SO1-178004)

---

## 1. Project Overview

This repository implements a complete end-to-end compiler and runtime pipeline for **Mini-Lang**, a statically typed imperative mini-language supporting `int` and `bool` variables, arithmetic/relational/logical expressions, nested `if`/`else` conditionals, `while` loops, lexical block scoping, and `print(expr);` output.

```text
Source (.src) ──▶ Lexer ──▶ Parser (AST) ──▶ Semantic Analyzer ──▶ TAC Codegen (.tac) ──▶ TAC Interpreter
```

*(Note: `Computer theory Proyect.py` is preserved in the repository root as the original third-partial prototype; the full production pipeline lives under `src/`, `scripts/`, `tests/`, and `docs/`.)*

---

## 2. Project Layout

```text
├── src/
│   ├── lexer/          # Regex-based scanner with line/column tracking & comments
│   ├── parser/         # Recursive-descent parser & structured AST dataclasses
│   ├── semantics/      # Scoped symbol table & static type checker
│   ├── ir/             # Three-Address Code (TAC) generator with short-circuit logic
│   ├── runtime/        # TAC interpreter / virtual machine
│   └── compiler.py     # End-to-end compilation driver
├── scripts/
│   ├── compile.py      # CLI compiler (compile.sh wrapper)
│   └── run.py          # CLI TAC runner (run.sh wrapper)
├── tests/
│   ├── basic/          # 4 basic tests (declarations, arithmetic, logic, relational)
│   ├── control_flow/   # 4 control-flow tests (if/else, nested if, while, while+if)
│   ├── errors/         # 4 negative semantic-error tests
│   ├── integration/    # 2 integration programs (factorial, fibonacci & GCD)
│   ├── run_tests.py    # Python unittest suite (19 tests total)
│   └── test_runner.sh  # Bash test & CLI verification script
├── docs/
│   ├── language-spec.md    # Formal tokens, CFG, typing rules, and TAC spec
│   ├── design-diagram.png  # Compiler pipeline diagram (PNG)
│   ├── design-diagram.svg  # Compiler pipeline diagram (SVG)
│   └── design-diagram.pdf  # Compiler pipeline diagram (PDF)
└── README.md
```

---

## 3. Quick Start (Build & Run)

### Requirements
- **Python 3.10+** (uses only the Python standard library; zero third-party packages required)
- **Bash** (optional, for `.sh` wrapper scripts)

### Compile a `.src` file to `.tac`
```bash
python3 scripts/compile.py tests/integration/13_factorial.src -o out.tac
# or using the bash wrapper:
bash scripts/compile.sh tests/integration/13_factorial.src -o out.tac
```

### Execute a `.tac` file
```bash
python3 scripts/run.py out.tac
# or using the bash wrapper:
bash scripts/run.sh out.tac
```

### Compile and run in one step
```bash
python3 scripts/compile.py tests/integration/13_factorial.src --run
```

### Run the full test suite (19 tests)
```bash
python3 tests/run_tests.py
# or via bash (also verifies CLI wrappers):
bash tests/test_runner.sh
```

---

## 4. Module Interfaces & Pipeline Invariants

| Stage | Input | Output | Error Type |
| :--- | :--- | :--- | :--- |
| **Lexer** (`src/lexer/scanner.py`) | Raw `.src` string | `List[Token]` (with `kind`, `value`, `line`, `column`) | `LexerError` |
| **Parser** (`src/parser/parser.py`) | `List[Token]` | `Program` AST (`src/parser/ast_nodes.py`) | `ParseError` |
| **Semantics** (`src/semantics/analyzer.py`) | `Program` AST | `SymbolTable` (validated AST) | `SemanticError` |
| **IR Codegen** (`src/ir/tac.py`) | Validated `Program` AST | `List[str]` (`.tac` instructions) | — |
| **Runtime** (`src/runtime/interpreter.py`) | `.tac` lines | `List[str]` (`print` output) | `TACRuntimeError` |

See the visual pipeline in [docs/design-diagram.png](docs/design-diagram.png) ([SVG](docs/design-diagram.svg) | [PDF](docs/design-diagram.pdf)) and the full formal specification in [docs/language-spec.md](docs/language-spec.md).

---

## 5. Three-Address Code (TAC) Instruction Set

| Instruction Form | Semantics |
| :--- | :--- |
| `x := y` | Copy value/literal `y` into `x` |
| `t := a op b` | Binary arithmetic (`+`, `-`, `*`, `/`) or comparison (`<`, `<=`, `>`, `>=`, `==`, `!=`) |
| `t := !a` / `t := -a` | Unary logical NOT or integer negation |
| `L1:` | Control-flow label target |
| `goto L1` | Unconditional jump to `L1` |
| `if cond goto L1` | Jump to `L1` if `cond` evaluates to `true` |
| `ifFalse cond goto L1` | Jump to `L1` if `cond` evaluates to `false` |
| `print val` | Output `val` (`true`/`false` for booleans, integer for ints) |

---

## 6. Worked Examples

### Example 1: Assignment & Arithmetic
**Source:**
```c
int a = 3;
int x;
x = a + 3;
print(x);
```
**Generated TAC:**
```text
a := 3
x := 0
t1 := a + 3
x := t1
print x
```
**Output:** `6`

### Example 2: Conditional (`if / else`)
**Source:**
```c
int x = 5;
int y = 10;
int z;
if (x < y) {
    z = 1;
} else {
    z = 0;
}
print(z);
```
**Generated TAC:**
```text
x := 5
y := 10
z := 0
t1 := x < y
ifFalse t1 goto L1
z := 1
goto L2
L1:
z := 0
L2:
print z
```
**Output:** `1`

### Example 3: Semantic Error Diagnostic
**Source:**
```c
int x = 10;
bool flag = true;
int z = x + flag;
```
**Compiler Diagnostic (Exit Code 1):**
```text
[SemanticError] Line 3, Column 11: Arithmetic operator '+' requires ('int', 'int'), got ('int', 'bool')
```

---

## 7. Error Handling & Known Limitations

- **Fail-fast diagnostics:** Lexer, parser, and semantic errors include exact 1-based **line and column** numbers and abort before code generation.
- **Runtime safety:** Division by zero and infinite loops (exceeding `1,000,000` TAC steps) raise `TACRuntimeError`.
- **Scope limitations (by design):**
  - Only `int` and `bool` types are supported (no floats, strings, arrays, or user-defined functions).
  - No advanced IR optimizations (e.g., SSA, constant folding, dead-code elimination).
  - Single-file compilation unit.

---

## 8. ABET Student Outcome 1 (SO1) Mapping

| ABET SO1 Criterion | Evidence in This Repository |
| :--- | :--- |
| **Identify** | Clear scoping of Mini-Lang features vs. non-goals, formal token/grammar boundaries, and explicit edge-case handling (operator precedence, shadowing, short-circuiting). |
| **Formulate** | Modular compiler architecture (`src/lexer`, `src/parser`, `src/semantics`, `src/ir`, `src/runtime`) grounded in regular expressions, LL(1) recursive-descent parsing, static type rules, and TAC IR. |
| **Evaluate solutions** | 19-case automated test suite (`tests/run_tests.py`) covering basic arithmetic/logic, control flow, 4 semantic error cases, and integration algorithms (factorial, Fibonacci, GCD). |
| **Apply resources** | Clean Python 3 implementation, reproducible CLI scripts (`scripts/compile.py`, `scripts/run.py`), automated bash/unittest verification, PlantUML architecture diagram, and Git version control. |
