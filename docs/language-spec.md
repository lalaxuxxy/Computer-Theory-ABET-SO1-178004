# Mini-Lang Language & TAC Specification

**Author:** Camila Garcia Alvarez (ID: `178004`)  
**Course:** Theory of Computation (`O26-LIS3042-1`)  
**Version:** 1.0

---

## 1. Introduction

**Mini-Lang** is a small, statically typed, imperative programming language designed for the Theory of Computation final compiler project. It compiles plain-text `.src` source files into **Three-Address Code (TAC)** `.tac` files, which are executed by a dedicated TAC interpreter.

---

## 2. Lexical Specification

### 2.1 Whitespace and Comments
- Whitespace (`' '`, `'\t'`, `'\r'`, `'\n'`) separates tokens and is otherwise ignored. Newlines increment the 1-based line counter.
- Single-line comments: `//` until the next `\n`.
- Multi-line block comments: `/* ... */` (non-nested). Unterminated `/*` raises `LexerError` with the opening line and column.

### 2.2 Keywords
Reserved words (case-sensitive):
`int`, `bool`, `true`, `false`, `if`, `else`, `while`, `print`

### 2.3 Identifiers & Literals
- **Identifier (`ID`):** `[a-zA-Z_][a-zA-Z0-9_]*` (excluding reserved keywords).
- **Integer Literal (`INT_LIT`):** `[0-9]+` (non-negative decimal integers; negative integers are formed via unary `-`).
- **Boolean Literals (`TRUE`, `FALSE`):** `true`, `false`.

### 2.4 Operators and Delimiters
- **Arithmetic:** `+`, `-`, `*`, `/`
- **Relational:** `<`, `<=`, `>`, `>=`, `==`, `!=`
- **Logical:** `&&`, `||`, `!`
- **Assignment:** `=`
- **Delimiters:** `;`, `,`, `(`, `)`, `{`, `}`

---

## 3. Context-Free Grammar (CFG)

The Mini-Lang grammar is LL(1)-compatible and parsed via recursive descent:

```ebnf
Program       ::= Statement* EOF

Statement     ::= VarDecl
                | Assignment
                | IfStmt
                | WhileStmt
                | PrintStmt
                | Block

Block         ::= "{" Statement* "}"
VarDecl       ::= Type ID [ "=" Expr ] ";"
Type          ::= "int" | "bool"
Assignment    ::= ID "=" Expr ";"
IfStmt        ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ]
WhileStmt     ::= "while" "(" Expr ")" Block
PrintStmt     ::= "print" "(" Expr ")" ";"

Expr          ::= LogicalOr
LogicalOr     ::= LogicalAnd ( "||" LogicalAnd )*
LogicalAnd    ::= Equality ( "&&" Equality )*
Equality      ::= Relational ( ( "==" | "!=" ) Relational )*
Relational    ::= Additive ( ( "<" | "<=" | ">" | ">=" ) Additive )*
Additive      ::= Multiplicative ( ( "+" | "-" ) Multiplicative )*
Multiplicative::= Unary ( ( "*" | "/" ) Unary )*
Unary         ::= ( "!" | "-" ) Unary | Primary
Primary       ::= INT_LIT | "true" | "false" | ID | "(" Expr ")"
```

### 3.1 Operator Precedence & Associativity (Highest to Lowest)
1. Parentheses `( ... )`, literals, identifiers
2. Unary `!`, `-` (right-associative)
3. Multiplicative `*`, `/` (left-associative)
4. Additive `+`, `-` (left-associative)
5. Relational `<`, `<=`, `>`, `>=` (left-associative)
6. Equality `==`, `!=` (left-associative)
7. Logical AND `&&` (left-associative, short-circuiting)
8. Logical OR `||` (left-associative, short-circuiting)

---

## 4. Static Semantics & Type System

Mini-Lang has two primitive types: `int` and `bool`. There are no implicit type conversions.

### 4.1 Scoping Rules
- Lexical block scoping: each `{ ... }` block creates a new nested scope in `SymbolTable`.
- **Declaration before use:** Every `VarRef` and `Assign` target must resolve to a symbol in the current or an enclosing scope.
- **No duplicate declarations in the same scope:** Re-declaring an identifier in the same block raises `SemanticError`. Inner blocks may shadow outer identifiers, and the TAC generator assigns unique IR names (`x_1`, `x_2`, ...) to prevent collisions in flat TAC storage.

### 4.2 Typing Rules
- **Declarations (`VarDecl`):** If an initializer `= expr` is present, `type(expr)` must equal the declared type. Uninitialized variables default to `0` (`int`) or `false` (`bool`).
- **Assignments (`Assign`):** `type(value)` must equal `type(target)`.
- **Control Flow (`IfStmt`, `WhileStmt`):** `type(condition)` must be `bool`.
- **Print (`PrintStmt`):** Accepts either `int` or `bool`.
- **Operators:**
  - `+`, `-`, `*`, `/`: `(int, int) -> int`
  - `<`, `<=`, `>`, `>=`: `(int, int) -> bool`
  - `==`, `!=`: `(T, T) -> bool` where `T` is `int` or `bool`
  - `&&`, `||`: `(bool, bool) -> bool`
  - `!`: `bool -> bool`
  - Unary `-`: `int -> int`

---

## 5. Three-Address Code (TAC) Specification

### 5.1 Operands & Storage
- **Temporaries:** `t1`, `t2`, ... generated monotonically for intermediate expression values.
- **Labels:** `L1`, `L2`, ... generated monotonically for branches and loops.
- **Variables:** Flat environment mapping IR variable names to runtime `int` or `bool` values.

### 5.2 Control-Flow Lowering
- **`if (cond) { A } else { B }`:**
  ```text
  <eval cond -> t>
  ifFalse t goto L_else
  <A>
  goto L_end
  L_else:
  <B>
  L_end:
  ```
- **`while (cond) { B }`:**
  ```text
  L_start:
  <eval cond -> t>
  ifFalse t goto L_end
  <B>
  goto L_start
  L_end:
  ```
- **Short-Circuit `a && b`:**
  ```text
  t_res := false
  <eval a -> t_a>
  ifFalse t_a goto L_end
  <eval b -> t_b>
  t_res := t_b
  L_end:
  ```
- **Short-Circuit `a || b`:**
  ```text
  t_res := true
  <eval a -> t_a>
  if t_a goto L_end
  <eval b -> t_b>
  t_res := t_b
  L_end:
  ```

---

## 6. Alignment with ABET SO1

- **Identify:** Formalizes the exact lexical, syntactic, and semantic boundaries of Mini-Lang.
- **Formulate:** Defines deterministic CFG rules, type-checking judgments, and TAC lowering patterns.
- **Evaluate solutions:** Provides verifiable invariants checked by automated unit and integration tests.
- **Apply resources:** Documents the standardized CLI and IR contract for reproducible execution.
