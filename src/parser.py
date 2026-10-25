from src.errors import ParserError
from src.lexer import TokenType


# Operators that take exactly two expressions
ARITHMETIC_OPERATORS = {
    TokenType.SUM_OF,
    TokenType.DIFF_OF,
    TokenType.PRODUKT_OF,
    TokenType.QUOSHUNT_OF,
    TokenType.MOD_OF,
    TokenType.BIGGR_OF,
    TokenType.SMALLR_OF,
}

BOOLEAN_OPERATORS = {
    TokenType.BOTH_OF,
    TokenType.EITHER_OF,
    TokenType.WON_OF,
    TokenType.NOT,
}

BOOLEAN_BINARY_OPERATORS = {
    TokenType.BOTH_OF,
    TokenType.EITHER_OF,
    TokenType.WON_OF,
}

COMPARISON_OPERATORS = {
    TokenType.BOTH_SAEM,
    TokenType.DIFFRINT,
}

# These expressions cannot be used as an operand of another operation
NON_NESTABLE_OPERATORS = {
    TokenType.SMOOSH,
    TokenType.ALL_OF,
    TokenType.ANY_OF,
}

EXPRESSION_OPERATORS = (
    ARITHMETIC_OPERATORS
    | BOOLEAN_OPERATORS
    | COMPARISON_OPERATORS
    | NON_NESTABLE_OPERATORS
    | {TokenType.MAEK, TokenType.I_IZ}
)

OPERAND_TYPES = {
    TokenType.VARIABLE_IDENTIFIER,
    TokenType.FUNCTION_IDENTIFIER,
    TokenType.NUMBR_LITERAL,
    TokenType.NUMBAR_LITERAL,
    TokenType.YARN_LITERAL,
    TokenType.TROOF_LITERAL,
}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]

        return None

    def advance(self):
        current_token = self.peek()

        if current_token is not None:
            self.pos += 1

        return current_token

    def expect(self, expected_token_type):
        current_token = self.peek()

        if current_token is None and len(self.tokens) > 0:
            raise ParserError(self.tokens[-1].line_num, expected_token_type, "End of Code")
        elif current_token is None and len(self.tokens) == 0:
            raise ParserError(1, "Code", "None")
        elif current_token.type != expected_token_type:
            raise ParserError(current_token.line_num, expected_token_type, current_token.type)

        return self.advance()

    def parse_expression(self):
        """Parse one expression and return a small nested parse tree."""
        return self._parse_expression()

    def _parse_expression(self, as_operand=False, in_multi_boolean=False):
        current_token = self.peek()

        # Report an error if an operator is missing its operand
        if current_token is None:
            if self.tokens:
                line_num = self.tokens[-1].line_num
            else:
                line_num = 1
            raise ParserError(line_num, "expression", "End of Code")

        # SMOOSH and the multi-operand boolean operators cannot be nested
        if as_operand and current_token.type in NON_NESTABLE_OPERATORS:
            raise ParserError(
                current_token.line_num,
                "an expression that can be used as an operand",
                current_token.type,
            )

        # ALL OF and ANY OF accept operands and boolean operations only
        if in_multi_boolean and current_token.type in EXPRESSION_OPERATORS:
            if current_token.type not in BOOLEAN_OPERATORS:
                raise ParserError(
                    current_token.line_num,
                    "a boolean operation or operand inside ALL OF / ANY OF",
                    current_token.type,
                )

        # Variables and literals are the simplest expressions
        if current_token.type in OPERAND_TYPES:
            self.advance()
            return {
                "type": current_token.type.name,
                "value": current_token.lexeme,
            }

        # Arithmetic, boolean and comparison operators take two operands
        if current_token.type in (
            ARITHMETIC_OPERATORS | BOOLEAN_BINARY_OPERATORS | COMPARISON_OPERATORS
        ):
            return self._parse_binary_operation(in_multi_boolean)

        # NOT takes one operand
        if current_token.type == TokenType.NOT:
            operator_token = self.advance()
            operand = self._parse_expression(
                as_operand=True,
                in_multi_boolean=in_multi_boolean,
            )
            return self._make_operation(operator_token, [operand])

        # SMOOSH accepts one or more operands separated by AN
        if current_token.type == TokenType.SMOOSH:
            return self._parse_smoosh()

        # MAEK takes an expression and a type, with an optional A
        if current_token.type == TokenType.MAEK:
            return self._parse_maek(in_multi_boolean)

        # ALL OF and ANY OF need at least two operands and a closing MKAY
        if current_token.type in {TokenType.ALL_OF, TokenType.ANY_OF}:
            return self._parse_multi_boolean()

        # A function call can also be used as an expression
        if current_token.type == TokenType.I_IZ:
            return self._parse_function_call(in_multi_boolean)

        raise ParserError(current_token.line_num, "expression", current_token.type)

    def _parse_binary_operation(self, in_multi_boolean=False):
        operator_token = self.advance()

        # Read the first operand, then require AN between the two operands
        first_operand = self._parse_expression(
            as_operand=True,
            in_multi_boolean=in_multi_boolean,
        )
        self.expect(TokenType.AN)

        # Read the second operand
        second_operand = self._parse_expression(
            as_operand=True,
            in_multi_boolean=in_multi_boolean,
        )

        return self._make_operation(operator_token, [first_operand, second_operand])

    def _parse_smoosh(self):
        operator_token = self.advance()
        operands = []

        # Parse each operand until there is no AN separator left
        operands.append(self._parse_expression(as_operand=True))

        while self.peek() is not None and self.peek().type == TokenType.AN:
            self.advance()
            operands.append(self._parse_expression(as_operand=True))

        return self._make_operation(operator_token, operands)

    def _parse_maek(self, in_multi_boolean=False):
        operator_token = self.advance()

        # Parse the value that will be converted to another type
        operand = self._parse_expression(
            as_operand=True,
            in_multi_boolean=in_multi_boolean,
        )

        # A is optional in this project's syntax requirements
        if self.peek() is not None and self.peek().type == TokenType.A:
            self.advance()

        # A type name must always follow the value
        type_token = self.expect(TokenType.TYPE_LITERAL)

        return {
            "type": "MAEK",
            "operator": operator_token.lexeme,
            "operand": operand,
            "target_type": type_token.lexeme,
        }

    def _parse_multi_boolean(self):
        operator_token = self.advance()
        operands = []

        # ALL OF and ANY OF must contain at least two operands
        operands.append(self._parse_expression(
            as_operand=True,
            in_multi_boolean=True,
        ))

        while self.peek() is not None and self.peek().type == TokenType.AN:
            self.advance()
            operands.append(self._parse_expression(
                as_operand=True,
                in_multi_boolean=True,
            ))

        # MKAY closes the whole multi-operand operation
        self.expect(TokenType.MKAY)

        # Require at least two operands for the multi-operand operators
        if len(operands) < 2:
            raise ParserError(
                operator_token.line_num,
                "at least two operands for ALL OF / ANY OF",
                "one operand",
            )

        return self._make_operation(operator_token, operands)

    def _parse_function_call(self, in_multi_boolean=False):
        operator_token = self.advance()

        # The function name must be an identifier
        function_name = self.peek()
        if function_name is None:
            self.expect(TokenType.VARIABLE_IDENTIFIER)
        elif function_name.type not in {
            TokenType.VARIABLE_IDENTIFIER,
            TokenType.FUNCTION_IDENTIFIER,
        }:
            raise ParserError(
                function_name.line_num,
                "function identifier",
                function_name.type,
            )
        else:
            self.advance()

        arguments = []

        # Each argument starts with YR; later arguments also need AN
        if self.peek() is not None and self.peek().type != TokenType.MKAY:
            self.expect(TokenType.YR)
            arguments.append(self._parse_expression(
                as_operand=True,
                in_multi_boolean=in_multi_boolean,
            ))

            while self.peek() is not None and self.peek().type == TokenType.AN:
                self.advance()
                self.expect(TokenType.YR)
                arguments.append(self._parse_expression(
                    as_operand=True,
                    in_multi_boolean=in_multi_boolean,
                ))

        # MKAY is required even when there are no arguments
        self.expect(TokenType.MKAY)

        return {
            "type": "FUNCTION_CALL",
            "operator": operator_token.lexeme,
            "name": function_name.lexeme,
            "arguments": arguments,
        }

    def _make_operation(self, operator_token, operands):
        return {
            "type": operator_token.type.name,
            "operator": operator_token.lexeme,
            "operands": operands,
        }