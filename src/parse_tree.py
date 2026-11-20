"""Build a parse tree from the methods the LOLCODE parser actually calls."""

from dataclasses import dataclass, field

from src.parser import (
    ARITHMETIC_OPERATORS,
    BOOLEAN_BINARY_OPERATORS,
    COMPARISON_OPERATORS,
    Parser,
)
from src.tokens import TokenType


@dataclass
class ParseTreeNode:
    label: str
    children: list["ParseTreeNode"] = field(default_factory=list)
    token_type: TokenType | None = None


class ParseTreeParser(Parser):
    def __init__(self, tokens):
        super().__init__(tokens)
        self.parse_tree = None
        self.node_stack = []

    def record_rule(self, name, method, *args, remove_if_empty=False, **kwargs):
        # Record each parser method as a parent of the tokens it consumes
        node = ParseTreeNode("<" + name + ">")
        if self.node_stack:
            self.node_stack[-1].children.append(node)
        else:
            self.parse_tree = node

        self.node_stack.append(node)
        try:
            return method(*args, **kwargs)
        finally:
            self.node_stack.pop()
            # skip_newlines is called even when there are no blank lines
            if remove_if_empty and not node.children and self.node_stack:
                self.node_stack[-1].children.remove(node)

    def advance(self):
        token = super().advance()
        if token is None or not self.node_stack:
            return token

        terminal_names = {
            TokenType.VARIABLE_IDENTIFIER: "varident",
            TokenType.FUNCTION_IDENTIFIER: "function_identifier",
            TokenType.LOOP_IDENTIFIER: "loop_identifier",
            TokenType.NUMBR_LITERAL: "numbr",
            TokenType.NUMBAR_LITERAL: "numbar",
            TokenType.YARN_LITERAL: "yarn",
            TokenType.TROOF_LITERAL: "troof",
            TokenType.TYPE_LITERAL: "type",
            TokenType.NEWLINE: "newline",
            TokenType.PLUS: "plus",
        }
        lexeme = "\\n" if token.type == TokenType.NEWLINE else token.lexeme
        if token.type in terminal_names:
            lexeme = terminal_names[token.type] + ": " + lexeme

        label = lexeme + " [" + token.type.name + "] (line " + str(token.line_num) + ")"
        self.node_stack[-1].children.append(ParseTreeNode(label, token_type=token.type))
        return token

    def parse_program(self):
        self.parse_tree = None
        self.node_stack = []
        try:
            # The real parser processes declarations and statements in loops
            return self.record_rule("program", super().parse_program)
        except Exception:
            self.parse_tree = None
            raise

    def skip_newlines(self):
        # Show only newline tokens that were actually skipped
        return self.record_rule(
            "skip_newlines", super().skip_newlines, remove_if_empty=True
        )

    def parse_variable_declaration(self):
        return self.record_rule("declaration", super().parse_variable_declaration)

    def parse_statement(self):
        return self.record_rule("statement", super().parse_statement)

    def parse_visible(self):
        # This parser accepts + within expressions and AN between print values
        return self.record_rule("print", super().parse_visible)

    def parse_gimmeh(self):
        return self.record_rule("input", super().parse_gimmeh)

    def parse_assignment(self):
        current = self.peek()
        next_token = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None
        kind = "recast" if next_token is not None and next_token.type == TokenType.IS_NOW_A else "assignment"
        return self.record_rule(kind, super().parse_assignment)

    def parse_statements_until(self, stop_tokens):
        # The original parser uses this method for block statements
        return self.record_rule("statements_until", super().parse_statements_until, stop_tokens)

    def parse_if_statement(self):
        return self.record_rule("if_then", super().parse_if_statement)

    def parse_switch_statement(self):
        return self.record_rule("switch", super().parse_switch_statement)

    def parse_loop_statement(self):
        return self.record_rule("loop", super().parse_loop_statement)

    def parse_break_statement(self):
        return self.record_rule("break", super().parse_break_statement)

    def parse_return_statement(self):
        return self.record_rule("return", super().parse_return_statement)

    def parse_function_definition(self):
        return self.record_rule("function", super().parse_function_definition)

    def parse_expression(self, allow_concatenation=False):
        return self.record_rule("expr", super().parse_expression, allow_concatenation)

    def _parse_expression(self, as_operand=False, in_multi_boolean=False, in_function_argument=False):
        # Keep each expression call and its actual nested child calls
        return self.record_rule(
            "operand" if as_operand else "expression_value",
            super()._parse_expression,
            as_operand,
            in_multi_boolean,
            in_function_argument,
        )

    def _parse_binary_operation(self, in_multi_boolean=False):
        token = self.peek()
        if token is not None and token.type in ARITHMETIC_OPERATORS:
            name = "arith"
        elif token is not None and token.type in BOOLEAN_BINARY_OPERATORS:
            name = "bool_binary"
        elif token is not None and token.type in COMPARISON_OPERATORS:
            name = "comparison"
        else:
            name = "binary_operation"
        return self.record_rule(name, super()._parse_binary_operation, in_multi_boolean)

    def _parse_smoosh(self, in_function_argument=False):
        return self.record_rule("smoosh", super()._parse_smoosh, in_function_argument)

    def _parse_maek(self, in_multi_boolean=False):
        return self.record_rule("maek", super()._parse_maek, in_multi_boolean)

    def _parse_multi_boolean(self):
        return self.record_rule("bool_multi", super()._parse_multi_boolean)

    def _parse_function_call(self, in_multi_boolean=False):
        return self.record_rule("func_call", super()._parse_function_call, in_multi_boolean)
