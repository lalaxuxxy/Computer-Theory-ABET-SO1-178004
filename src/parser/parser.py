"""Recursive-descent parser for Mini-Lang.

Converts a Token stream into a structured Program AST while enforcing
operator precedence, associativity, and nested block structure.
"""

from __future__ import annotations

from typing import Callable, List, Optional, Tuple

from src.lexer import Token

from .ast_nodes import (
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


class ParseError(Exception):
    """Raised when the token stream violates Mini-Lang grammar."""

    def __init__(self, message: str, token: Token) -> None:
        self.line = token.line
        self.column = token.column
        self.token = token
        super().__init__(
            f"[SyntaxError] Line {token.line}, Column {token.column}: {message} "
            f"(got {token.kind} {token.value!r})"
        )


class Parser:
    """Recursive-descent parser for Mini-Lang."""

    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        """Return the current lookahead token."""
        return self.tokens[self.pos]

    def check(self, *kinds: str) -> bool:
        """Return True if the current token matches any of the given kinds."""
        return self.current().kind in kinds

    def advance(self) -> Token:
        """Consume and return the current token."""
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def expect(self, kind: str, message: Optional[str] = None) -> Token:
        """Consume a token of the expected kind or raise ParseError."""
        tok = self.current()
        if tok.kind != kind:
            msg = message or f"Expected {kind}"
            raise ParseError(msg, tok)
        return self.advance()

    def parse_program(self) -> Program:
        """Parse a sequence of top-level statements until EOF."""
        statements: List[Stmt] = []
        while not self.check("EOF"):
            statements.append(self.parse_statement())
        return Program(statements=statements)

    def parse_statement(self) -> Stmt:
        """Parse a single Mini-Lang statement."""
        tok = self.current()
        if tok.kind in ("INT", "BOOL"):
            return self.parse_var_decl()
        if tok.kind == "ID":
            return self.parse_assignment()
        if tok.kind == "IF":
            return self.parse_if()
        if tok.kind == "WHILE":
            return self.parse_while()
        if tok.kind == "PRINT":
            return self.parse_print()
        if tok.kind == "LBRACE":
            return self.parse_block()
        raise ParseError("Expected a statement", tok)

    def parse_block(self) -> Block:
        """Parse a brace-delimited block: { statement* }."""
        lbrace = self.expect("LBRACE", "Expected '{' to start block")
        stmts: List[Stmt] = []
        while not self.check("RBRACE", "EOF"):
            stmts.append(self.parse_statement())
        self.expect("RBRACE", "Expected '}' to close block")
        return Block(statements=stmts, line=lbrace.line, column=lbrace.column)

    def parse_var_decl(self) -> VarDecl:
        """Parse variable declaration: (int | bool) ID [= expr] ;"""
        type_tok = self.advance()
        var_type = "int" if type_tok.kind == "INT" else "bool"
        id_tok = self.expect("ID", "Expected variable identifier after type")
        initializer: Optional[Expr] = None
        if self.check("ASSIGN"):
            self.advance()
            initializer = self.parse_expression()
        self.expect("SEMICOLON", "Expected ';' after variable declaration")
        return VarDecl(
            var_type=var_type,
            name=id_tok.value,
            initializer=initializer,
            line=type_tok.line,
            column=type_tok.column,
        )

    def parse_assignment(self) -> Assign:
        """Parse assignment statement: ID = expr ;"""
        id_tok = self.expect("ID", "Expected identifier")
        self.expect("ASSIGN", "Expected '=' in assignment")
        value = self.parse_expression()
        self.expect("SEMICOLON", "Expected ';' after assignment")
        return Assign(
            name=id_tok.value,
            value=value,
            line=id_tok.line,
            column=id_tok.column,
        )

    def parse_if(self) -> IfStmt:
        """Parse conditional: if (expr) block [else (if_stmt | block)]"""
        if_tok = self.expect("IF", "Expected 'if'")
        self.expect("LPAREN", "Expected '(' after 'if'")
        condition = self.parse_expression()
        self.expect("RPAREN", "Expected ')' after 'if' condition")
        then_branch = self.parse_block()
        else_branch: Optional[Block] = None
        if self.check("ELSE"):
            else_tok = self.advance()
            if self.check("IF"):
                nested_if = self.parse_if()
                else_branch = Block(
                    statements=[nested_if],
                    line=else_tok.line,
                    column=else_tok.column,
                )
            else:
                else_branch = self.parse_block()
        return IfStmt(
            condition=condition,
            then_branch=then_branch,
            else_branch=else_branch,
            line=if_tok.line,
            column=if_tok.column,
        )

    def parse_while(self) -> WhileStmt:
        """Parse loop: while (expr) block"""
        while_tok = self.expect("WHILE", "Expected 'while'")
        self.expect("LPAREN", "Expected '(' after 'while'")
        condition = self.parse_expression()
        self.expect("RPAREN", "Expected ')' after 'while' condition")
        body = self.parse_block()
        return WhileStmt(
            condition=condition,
            body=body,
            line=while_tok.line,
            column=while_tok.column,
        )

    def parse_print(self) -> PrintStmt:
        """Parse print statement: print(expr);"""
        print_tok = self.expect("PRINT", "Expected 'print'")
        self.expect("LPAREN", "Expected '(' after 'print'")
        expr = self.parse_expression()
        self.expect("RPAREN", "Expected ')' after 'print' argument")
        self.expect("SEMICOLON", "Expected ';' after print statement")
        return PrintStmt(expr=expr, line=print_tok.line, column=print_tok.column)

    # ---- Expression parsing with precedence climbing ----

    def parse_expression(self) -> Expr:
        """Parse any expression starting at lowest precedence (||)."""
        return self.parse_logical_or()

    def _parse_left_assoc(
        self, next_level: Callable[[], Expr], op_kinds: Tuple[str, ...]
    ) -> Expr:
        expr = next_level()
        while self.check(*op_kinds):
            op_tok = self.advance()
            right = next_level()
            expr = BinaryOp(
                op=op_tok.value,
                left=expr,
                right=right,
                line=op_tok.line,
                column=op_tok.column,
            )
        return expr

    def parse_logical_or(self) -> Expr:
        return self._parse_left_assoc(self.parse_logical_and, ("OR",))

    def parse_logical_and(self) -> Expr:
        return self._parse_left_assoc(self.parse_equality, ("AND",))

    def parse_equality(self) -> Expr:
        return self._parse_left_assoc(self.parse_relational, ("EQ", "NE"))

    def parse_relational(self) -> Expr:
        return self._parse_left_assoc(self.parse_additive, ("LT", "LE", "GT", "GE"))

    def parse_additive(self) -> Expr:
        return self._parse_left_assoc(self.parse_multiplicative, ("PLUS", "MINUS"))

    def parse_multiplicative(self) -> Expr:
        return self._parse_left_assoc(self.parse_unary, ("STAR", "SLASH"))

    def parse_unary(self) -> Expr:
        if self.check("NOT", "MINUS"):
            op_tok = self.advance()
            operand = self.parse_unary()
            return UnaryOp(
                op=op_tok.value,
                operand=operand,
                line=op_tok.line,
                column=op_tok.column,
            )
        return self.parse_primary()

    def parse_primary(self) -> Expr:
        tok = self.current()
        if tok.kind == "INT_LIT":
            self.advance()
            return IntLiteral(value=int(tok.value), line=tok.line, column=tok.column)
        if tok.kind == "TRUE":
            self.advance()
            return BoolLiteral(value=True, line=tok.line, column=tok.column)
        if tok.kind == "FALSE":
            self.advance()
            return BoolLiteral(value=False, line=tok.line, column=tok.column)
        if tok.kind == "ID":
            self.advance()
            return VarRef(name=tok.value, line=tok.line, column=tok.column)
        if tok.kind == "LPAREN":
            self.advance()
            expr = self.parse_expression()
            self.expect("RPAREN", "Expected ')' after grouped expression")
            return expr
        raise ParseError("Expected expression", tok)


def parse(tokens: List[Token]) -> Program:
    """Convenience function to parse a list of Tokens into a Program AST."""
    return Parser(tokens).parse_program()
