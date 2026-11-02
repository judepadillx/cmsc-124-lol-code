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

        self.block_stack = []  # Stack to keep track of nested blocks
        self.wazzup_used = False  # Flag to track if WAZZUP is used in the program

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

    def parse_program(self):
        """Parse the entire program and return a parse tree."""

        # HAI must be the first token
        self.expect(TokenType.HAI)
        self.expect(TokenType.NEWLINE)

        self.skip_newlines()

        # WAZZUP must follow HAI
        self.expect(TokenType.WAZZUP)
        self.wazzup_used = True
        self.expect(TokenType.NEWLINE)

        # Parse variable declarations
        declarations = []

        self.skip_newlines()

        while self.peek() is not None and self.peek().type != TokenType.BUHBYE:
            declarations.append(self.parse_variable_declaration())
            self.skip_newlines()

        self.expect(TokenType.BUHBYE)
        self.expect(TokenType.NEWLINE)

        # Parse program statements
        statements = []

        self.skip_newlines()

        while self.peek() is not None and self.peek().type != TokenType.KTHXBYE:
            statements.append(self.parse_statement())
            self.skip_newlines()

        self.expect(TokenType.KTHXBYE)

        # Allow the program to end immediately after KTHXBYE. If a newline exists, consume it.
        if self.peek() is not None and self.peek().type == TokenType.NEWLINE:
            self.advance()

        self.skip_newlines()

        # No tokens should remain after the program terminator
        if self.peek() is not None:
            current_token = self.peek()
            raise ParserError(current_token.line_num, "End of Code", current_token.type)

        return {
            "type": "PROGRAM",
            "declarations": declarations,
            "statements": statements,
        }

    def parse_variable_declaration(self):
        """Parse a variable declaration and return a parse tree node."""
        self.expect(TokenType.I_HAS_A)
        variable_token = self.expect(TokenType.VARIABLE_IDENTIFIER)

        # Check for optional initialization
        initial_value = None

        if self.peek() is not None and self.peek().type == TokenType.ITZ:
            self.advance()  # Consume ITZ
            initial_value = self.parse_expression()

        self.expect(TokenType.NEWLINE)

        return {
            "type": "VARIABLE_DECLARATION",
            "name": variable_token.lexeme,
            "initial_value": initial_value,
        }

    def parse_statement(self):
        """Parse a statement and return a parse tree node."""
        current_token = self.peek()

        # Error if statement is missing
        if current_token is None:
            raise ParserError(self.tokens[-1].line_num, "statement", "End of Code")

        if current_token.type == TokenType.VISIBLE:
            return self.parse_visible()

        elif current_token.type == TokenType.GIMMEH:
            return self.parse_gimmeh()

        # Function definition
        elif current_token.type == TokenType.HOW_IZ_I:
            return self.parse_function_definition()

        # Function call
        elif current_token.type == TokenType.I_IZ:
            expression = self.parse_expression()
            self.expect(TokenType.NEWLINE)
            return expression

        # Assignment or typecasting
        elif current_token.type == TokenType.VARIABLE_IDENTIFIER:

            if (
                self.pos + 1 < len(self.tokens)
                and self.tokens[self.pos + 1].type in {
                    TokenType.R,
                    TokenType.IS_NOW_A
                }
            ):
                return self.parse_assignment()

            else:
                expression = self.parse_expression()
                self.expect(TokenType.NEWLINE)
                return expression

        # Control-flow statements
        elif current_token.type == TokenType.O_RLY:
            return self.parse_if_statement()

        elif current_token.type == TokenType.WTF:
            return self.parse_switch_statement()

        elif current_token.type == TokenType.IM_IN_YR:
            return self.parse_loop_statement()

        elif current_token.type == TokenType.GTFO:
            return self.parse_break_statement()

        elif current_token.type == TokenType.FOUND_YR:
            return self.parse_return_statement()

        # Standalone expressions
        else:
            expression = self.parse_expression()
            self.expect(TokenType.NEWLINE)
            return expression

    def parse_visible(self):
        """Parse a VISIBLE statement and return a parse tree node."""
        self.expect(TokenType.VISIBLE)

        # Parse the first expression
        self.parse_expression()

        # Parse additional expressions separated by AN
        while self.peek() is not None and self.peek().type == TokenType.AN:
            self.advance()
            self.parse_expression()

        self.expect(TokenType.NEWLINE)

        return {"type": "VISIBLE"}

    def parse_gimmeh(self):
        """Parse a GIMMEH statement and return a parse tree node."""
        self.expect(TokenType.GIMMEH)
        variable_token = self.expect(TokenType.VARIABLE_IDENTIFIER)
        self.expect(TokenType.NEWLINE)

        return {
            "type": "GIMMEH",
            "variable": variable_token.lexeme,
        }
    
    def parse_assignment(self):
        """Parse an assignment statement and return a parse tree node."""
        variable = self.expect(TokenType.VARIABLE_IDENTIFIER)

        # Normal assignment
        current_token = self.peek()
        if current_token is not None and current_token.type == TokenType.R:
            self.advance()  # Consume R
            expression = self.parse_expression()
            self.expect(TokenType.NEWLINE)

            return {
                "type": "ASSIGNMENT",
                "variable": variable.lexeme,
                "expression": expression,
            }

        # Typecasting assignment
        elif self.peek() is not None and self.peek().type == TokenType.IS_NOW_A:
            self.advance()  # Consume IS NOW A
            type_token = self.expect(TokenType.TYPE_LITERAL)
            self.expect(TokenType.NEWLINE)

            return {
                "type": "TYPECAST_ASSIGNMENT",
                "variable": variable.lexeme,
                "target_type": type_token.lexeme,
            }

        else:
            current_token = self.peek()
            if current_token is None:
                self.expect(TokenType.R)  # Raise error for missing R
            
            raise ParserError(current_token.line_num, "R or IS NOW A", current_token.type)

    def skip_newlines(self):
        """Skip any consecutive NEWLINE tokens."""
        while self.peek() is not None and self.peek().type == TokenType.NEWLINE:
            self.advance()

    def parse_statements_until(self, stop_tokens):
        statements = []

        self.skip_newlines()
        while self.peek() is not None and self.peek().type not in stop_tokens:
            statements.append(self.parse_statement())
            self.skip_newlines()

        return statements

    def parse_if_statement(self):
        """Parse an O RLY? statement and return a parse tree node."""
        self.expect(TokenType.O_RLY)
        self.expect(TokenType.NEWLINE)

        self.block_stack.append("IF")

        self.expect(TokenType.YA_RLY)
        self.expect(TokenType.NEWLINE)

        ya_statements = self.parse_statements_until({TokenType.MEBBE, TokenType.NO_WAI, TokenType.OIC})
        
        mebbe_branches = []
        while self.peek() is not None and self.peek().type == TokenType.MEBBE:
            self.advance()  # Consume MEBBE
            
            condition = self.parse_expression()
            self.expect(TokenType.NEWLINE)

            statements = self.parse_statements_until({TokenType.MEBBE, TokenType.NO_WAI, TokenType.OIC})

            mebbe_branches.append({
                "condition": condition,
                "statements": statements,
            })
        
        no_wai_statements = []
        if self.peek() is not None and self.peek().type == TokenType.NO_WAI:
            self.advance()  # Consume NO WAI
            self.expect(TokenType.NEWLINE)

            no_wai_statements = self.parse_statements_until({TokenType.OIC})

        self.expect(TokenType.OIC)
        self.expect(TokenType.NEWLINE)

        self.block_stack.pop()

        return {
            "type": "IF",
            "ya_rly": ya_statements,
            "mebbe": mebbe_branches,
            "no_wai": no_wai_statements,
        }


    def parse_switch_statement(self):
        """Parse a WTF? statement and return a parse tree node."""
        self.expect(TokenType.WTF)
        self.expect(TokenType.NEWLINE)

        self.block_stack.append("SWITCH")

        cases = []
        default_statements = []
        has_default = False

        while self.peek() is not None and self.peek().type == TokenType.OMG:
            self.advance()  # Consume OMG

            case_value = self.parse_expression()
            self.expect(TokenType.NEWLINE)

            statements = self.parse_statements_until({TokenType.OMG, TokenType.OMGWTF, TokenType.OIC})

            cases.append({
                "value": case_value,
                "statements": statements,
            })

        if not cases:
            current_token = self.peek()
            if current_token is None:
                self.expect(TokenType.OMG)  # Raise error for missing OMG

            raise ParserError(current_token.line_num, "OMG", current_token.type)
        
        if self.peek() is not None and self.peek().type == TokenType.OMGWTF:
            self.advance()  # Consume OMGWTF
            self.expect(TokenType.NEWLINE)

            has_default = True
            default_statements = self.parse_statements_until({TokenType.OIC})

        self.expect(TokenType.OIC)
        self.expect(TokenType.NEWLINE)

        self.block_stack.pop()

        return {
            "type": "SWITCH",
            "cases": cases,
            "default": default_statements if has_default else None,
        }

    def parse_loop_statement(self):
        self.expect(TokenType.IM_IN_YR)
        loop_name = self.expect(TokenType.VARIABLE_IDENTIFIER)
        current_token = self.peek()

        if current_token is None:
            self.expect(TokenType.UPPIN) 
        
        if current_token.type not in {TokenType.UPPIN, TokenType.NERFIN}:
            raise ParserError(current_token.line_num, "UPPIN or NERFIN", current_token.type)
        
        operation = self.advance()  # Consume UPPIN or NERFIN
        self.expect(TokenType.YR)
        variable = self.expect(TokenType.VARIABLE_IDENTIFIER)
        
        current_token = self.peek()
        if current_token is None:
            self.expect(TokenType.TIL)

        if current_token.type not in {TokenType.TIL, TokenType.WILE}:
            raise ParserError(current_token.line_num, "TIL or WILE", current_token.type)

        condition_type = self.advance()  # Consume TIL or WILE
        condition = self.parse_expression()

        self.expect(TokenType.NEWLINE)

        self.block_stack.append("LOOP")

        statements = self.parse_statements_until({TokenType.IM_OUTTA_YR})
        self.expect(TokenType.IM_OUTTA_YR)

        closing_name = self.expect(TokenType.VARIABLE_IDENTIFIER)
        if closing_name.lexeme != loop_name.lexeme:
            raise ParserError(closing_name.line_num, loop_name.lexeme, closing_name.lexeme)

        self.expect(TokenType.NEWLINE)
        self.block_stack.pop()

        return {
            "type": "LOOP",
            "name": loop_name.lexeme,
            "operation": operation.lexeme,
            "variable": variable.lexeme,
            "condition_type": condition_type.lexeme,
            "condition": condition,
            "statements": statements,
        }

    def parse_break_statement(self):
        """Parse a GTFO statement and return a parse tree node."""
        token = self.expect(TokenType.GTFO)

        if not any(block in {"LOOP", "SWITCH", "FUNCTION"}
                for block in self.block_stack):
            raise ParserError(
                token.line_num,
                "GTFO inside a loop, switch, or function",
                token.type
            )

        self.expect(TokenType.NEWLINE)

        return {
            "type": "GTFO"
        }


    def parse_return_statement(self):
        """Parse a FOUND YR statement and return a parse tree node."""
        token = self.expect(TokenType.FOUND_YR)

        if "FUNCTION" not in self.block_stack:
            raise ParserError(
                token.line_num,
                "FOUND YR inside a function",
                token.type
            )

        expression = self.parse_expression()

        self.expect(TokenType.NEWLINE)

        return {
            "type": "RETURN",
            "expression": expression
        }

    def parse_function_definition(self):
        """Parse a HOW IZ I statement and return a parse tree node."""
        self.expect(TokenType.HOW_IZ_I)

        function_name = self.expect(TokenType.VARIABLE_IDENTIFIER)

        parameters = []

        if self.peek() is not None and self.peek().type == TokenType.YR:
            self.advance()

            parameter = self.expect(TokenType.VARIABLE_IDENTIFIER)
            parameters.append(parameter.lexeme)

            while self.peek() is not None and self.peek().type == TokenType.AN:
                self.advance()
                self.expect(TokenType.YR)

                parameter = self.expect(TokenType.VARIABLE_IDENTIFIER)
                parameters.append(parameter.lexeme)

        self.expect(TokenType.NEWLINE)

        self.block_stack.append("FUNCTION")

        statements = self.parse_statements_until({
            TokenType.IF_U_SAY_SO
        })

        self.expect(TokenType.IF_U_SAY_SO)
        self.expect(TokenType.NEWLINE)

        self.block_stack.pop()

        return {
            "type": "FUNCTION_DEFINITION",
            "name": function_name.lexeme,
            "parameters": parameters,
            "statements": statements
        }


    def parse_expression(self):
        """Parse one expression and return a small nested parse tree."""
        first_operand = self._parse_expression()

        operands = [first_operand]

        while self.peek() is not None and self.peek().type == TokenType.PLUS:
            operator = self.advance()

            next_operand = self._parse_expression(as_operand=True)
            operands.append(next_operand)

        if len(operands) == 1:
            return first_operand

        return {
            "type": "CONCATENATION",
            "operands": operands
        }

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