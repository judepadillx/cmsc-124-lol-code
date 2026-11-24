from src.ast_nodes import (
    Assignment,
    Break,
    Case,
    Concatenation,
    FunctionCall,
    FunctionDefinition,
    Gimmeh,
    If,
    Loop,
    Maek,
    MebbeBranch,
    Operand,
    Operation,
    Program,
    Return,
    Switch,
    TypecastAssignment,
    VariableDeclaration,
    Visible,
)
from src.errors import ParserError
from src.tokens import TokenType
from src.values import DataType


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
        """Parse the entire program and return a Program node."""

        self.skip_newlines()

        # Parse function definitions before HAI
        external_functions = []

        while self.peek() is not None and self.peek().type == TokenType.HOW_IZ_I:
            external_functions.append(self.parse_function_definition())
            self.skip_newlines()

        self.skip_newlines()

        # HAI marks the beginning of the main program
        hai_token = self.expect(TokenType.HAI)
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

        self.skip_newlines()

        # Parse function definitions after KTHXBYE
        while self.peek() is not None and self.peek().type == TokenType.HOW_IZ_I:
            external_functions.append(self.parse_function_definition())
            self.skip_newlines()

        self.skip_newlines()

        # No tokens should remain after the program terminator
        if self.peek() is not None:
            current_token = self.peek()
            raise ParserError(current_token.line_num, "End of Code", current_token.type)

        # Register external functions before executing main statements
        statements = external_functions + statements
        
        return Program(hai_token.line_num, declarations, statements)

    def parse_variable_declaration(self):
        """Parse a variable declaration and return a VariableDeclaration node."""
        keyword = self.expect(TokenType.I_HAS_A)
        variable_token = self.expect(TokenType.VARIABLE_IDENTIFIER)

        # Check for optional initialization
        initial_value = None

        if self.peek() is not None and self.peek().type == TokenType.ITZ:
            self.advance()  # Consume ITZ
            initial_value = self.parse_expression()

        self.expect(TokenType.NEWLINE)

        return VariableDeclaration(keyword.line_num, variable_token.lexeme, initial_value)

    def parse_statement(self):
        """Parse a statement and return its node."""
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

        elif current_token.type in {
            TokenType.YA_RLY,
            TokenType.MEBBE,
            TokenType.NO_WAI,
            TokenType.OIC,
        }:
            raise ParserError(
                current_token.line_num,
                "a valid control-flow block",
                current_token.type,
            )

        # Standalone expressions
        else:
            expression = self.parse_expression()
            self.expect(TokenType.NEWLINE)
            return expression

    def parse_visible(self):
        """Parse a VISIBLE statement and return a Visible node."""
        keyword = self.expect(TokenType.VISIBLE)

        # Parse the first expression
        operands = [self.parse_expression(allow_concatenation=True)]

        # Parse additional expressions separated by AN
        while self.peek() is not None and self.peek().type == TokenType.AN:
            self.advance()
            operands.append(self.parse_expression(allow_concatenation=True))

        self.expect(TokenType.NEWLINE)

        return Visible(keyword.line_num, operands)

    def parse_gimmeh(self):
        """Parse a GIMMEH statement and return a Gimmeh node."""
        keyword = self.expect(TokenType.GIMMEH)
        variable_token = self.expect(TokenType.VARIABLE_IDENTIFIER)
        self.expect(TokenType.NEWLINE)

        return Gimmeh(keyword.line_num, variable_token.lexeme)

    def parse_assignment(self):
        """Parse an assignment statement and return its node."""
        variable = self.expect(TokenType.VARIABLE_IDENTIFIER)

        # Normal assignment
        current_token = self.peek()
        if current_token is not None and current_token.type == TokenType.R:
            self.advance()  # Consume R
            expression = self.parse_expression()
            self.expect(TokenType.NEWLINE)

            return Assignment(variable.line_num, variable.lexeme, expression)

        # Typecasting assignment
        elif self.peek() is not None and self.peek().type == TokenType.IS_NOW_A:
            self.advance()  # Consume IS NOW A
            type_token = self.expect(TokenType.TYPE_LITERAL)
            self.expect(TokenType.NEWLINE)

            return TypecastAssignment(variable.line_num, variable.lexeme, DataType[type_token.lexeme])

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
        """Parse an O RLY? statement and return an If node."""
        keyword = self.expect(TokenType.O_RLY)
        self.expect(TokenType.NEWLINE)

        self.block_stack.append("IF")

        self.expect(TokenType.YA_RLY)
        self.expect(TokenType.NEWLINE)

        ya_statements = self.parse_statements_until({TokenType.MEBBE, TokenType.NO_WAI, TokenType.OIC})

        mebbe_branches = []
        while self.peek() is not None and self.peek().type == TokenType.MEBBE:
            mebbe_token = self.advance()  # Consume MEBBE

            condition = self.parse_expression()
            self.expect(TokenType.NEWLINE)

            statements = self.parse_statements_until({TokenType.MEBBE, TokenType.NO_WAI, TokenType.OIC})

            mebbe_branches.append(MebbeBranch(mebbe_token.line_num, condition, statements))

        no_wai_statements = []
        if self.peek() is not None and self.peek().type == TokenType.NO_WAI:
            self.advance()  # Consume NO WAI
            self.expect(TokenType.NEWLINE)

            no_wai_statements = self.parse_statements_until({TokenType.OIC})

        self.expect(TokenType.OIC)
        self.expect(TokenType.NEWLINE)

        self.block_stack.pop()

        return If(keyword.line_num, ya_statements, mebbe_branches, no_wai_statements)

    def parse_switch_statement(self):
        """Parse a WTF? statement and return a Switch node."""
        keyword = self.expect(TokenType.WTF)
        self.expect(TokenType.NEWLINE)

        self.block_stack.append("SWITCH")

        cases = []
        default_statements = []
        has_default = False

        while self.peek() is not None and self.peek().type == TokenType.OMG:
            omg_token = self.advance()  # Consume OMG

            case_value = self.peek()

            if case_value is None or case_value.type not in {
                TokenType.NUMBR_LITERAL,
                TokenType.NUMBAR_LITERAL,
                TokenType.YARN_LITERAL,
                TokenType.TROOF_LITERAL,
                TokenType.VARIABLE_IDENTIFIER,
            }:
                line_num = case_value.line_num if case_value else omg_token.line_num
                found = case_value.type if case_value else None
                raise ParserError(line_num, "literal value for OMG case", found)

            case_value = self.advance()
            case_value = Operand(case_value.line_num, case_value.type, case_value.lexeme)

            self.expect(TokenType.NEWLINE)

            statements = self.parse_statements_until({TokenType.OMG, TokenType.OMGWTF, TokenType.OIC})

            cases.append(Case(omg_token.line_num, case_value, statements))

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

        return Switch(
            keyword.line_num,
            cases,
            default_statements if has_default else None,
        )

    def parse_loop_statement(self):
        """Parse an IM IN YR loop and return a Loop node."""
        keyword = self.expect(TokenType.IM_IN_YR)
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

        if current_token is not None and current_token.type in {TokenType.TIL, TokenType.WILE}:
            condition_type = self.advance().type
            condition = self.parse_expression()
        else:
            condition_type = None
            condition = None

        self.expect(TokenType.NEWLINE)

        self.block_stack.append("LOOP")

        statements = self.parse_statements_until({TokenType.IM_OUTTA_YR})
        self.expect(TokenType.IM_OUTTA_YR)

        closing_name = self.expect(TokenType.VARIABLE_IDENTIFIER)
        if closing_name.lexeme != loop_name.lexeme:
            raise ParserError(closing_name.line_num, loop_name.lexeme, closing_name.lexeme)

        self.expect(TokenType.NEWLINE)
        self.block_stack.pop()

        return Loop(
            keyword.line_num,
            loop_name.lexeme,
            operation.type,
            variable.lexeme,
            condition_type,
            condition,
            statements,
        )

    def parse_break_statement(self):
        """Parse a GTFO statement and return a Break node."""
        token = self.expect(TokenType.GTFO)

        if not any(block in {"LOOP", "SWITCH", "FUNCTION"}
                   for block in self.block_stack):
            raise ParserError(
                token.line_num,
                "GTFO inside a loop, switch, or function",
                token.type
            )

        self.expect(TokenType.NEWLINE)

        return Break(token.line_num)

    def parse_return_statement(self):
        """Parse a FOUND YR statement and return a Return node."""
        token = self.expect(TokenType.FOUND_YR)

        if "FUNCTION" not in self.block_stack:
            raise ParserError(
                token.line_num,
                "FOUND YR inside a function",
                token.type
            )

        expression = self.parse_expression()

        self.expect(TokenType.NEWLINE)

        return Return(token.line_num, expression)

    def parse_function_definition(self):
        """Parse a HOW IZ I statement and return a FunctionDefinition node."""
        keyword = self.expect(TokenType.HOW_IZ_I)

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

        # Require a newline if another token follows.
        # EOF immediately after IF U SAY SO is allowed.
        if self.peek() is not None:
            self.expect(TokenType.NEWLINE)

        self.block_stack.pop()

        return FunctionDefinition(
            keyword.line_num,
            function_name.lexeme,
            parameters,
            statements,
        )

    def parse_expression(self, allow_concatenation=False):
        """Parse one expression and return its node."""
        first_operand = self._parse_expression()

        # Allow + only in VISIBLE statements
        if not allow_concatenation:
            return first_operand

        operands = [first_operand]

        # Read additional expressions separated by +
        while self.peek() is not None and self.peek().type == TokenType.PLUS:
            self.advance()
            operands.append(self._parse_expression())

        if len(operands) == 1:
            return first_operand
        return Concatenation(first_operand.line_num, operands)

    def _parse_expression(self, as_operand=False, in_multi_boolean=False, in_function_argument=False):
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
            return Operand(
                current_token.line_num,
                current_token.type,
                current_token.lexeme,
            )

        # Arithmetic, boolean and comparison operators take two operands
        if current_token.type in (
            ARITHMETIC_OPERATORS | BOOLEAN_BINARY_OPERATORS | COMPARISON_OPERATORS
        ):
            return self._parse_binary_operation(in_multi_boolean=False)

        # NOT takes one operand
        if current_token.type == TokenType.NOT:
            operator_token = self.advance()
            operand = self._parse_expression(
                as_operand=True,
                in_multi_boolean=False,
            )
            return self._make_operation(operator_token, [operand])

        # SMOOSH accepts one or more operands separated by AN
        if current_token.type == TokenType.SMOOSH:
            return self._parse_smoosh(in_function_argument=in_function_argument)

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

    def _parse_smoosh(self, in_function_argument=False):
        operator_token = self.advance()
        operands = []

        # Parse each operand until there is no AN separator left
        operands.append(self._parse_expression(as_operand=True))

        while self.peek() is not None and self.peek().type == TokenType.AN:
            # Leave AN YR for the next function argument
            if (
                in_function_argument
                and self.pos + 1 < len(self.tokens)
                and self.tokens[self.pos + 1].type == TokenType.YR
            ):
                break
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

        return Maek(
            operator_token.line_num,
            operator_token.lexeme,
            operand,
            DataType[type_token.lexeme],
        )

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
                in_multi_boolean=in_multi_boolean,
                in_function_argument=True,
            ))

            while self.peek() is not None and self.peek().type == TokenType.AN:
                self.advance()
                self.expect(TokenType.YR)
                arguments.append(self._parse_expression(
                    in_multi_boolean=in_multi_boolean,
                    in_function_argument=True,
                ))

        # MKAY is required even when there are no arguments
        self.expect(TokenType.MKAY)

        return FunctionCall(
            operator_token.line_num,
            operator_token.type,
            function_name.lexeme,
            arguments,
        )

    def _make_operation(self, operator_token, operands):
        return Operation(
            operator_token.line_num,
            operator_token.type,
            operator_token.lexeme,
            operands,
        )