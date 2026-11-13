from src.ast_nodes import (
    VariableDeclaration, 
    Operand,
    Operation, 
    Concatenation, 
    Maek, 
    FunctionCall, 
    Visible,
    Assignment,
    Gimmeh,
    TypecastAssignment,
    If,
    MebbeBranch,
    Switch, 
    Case,
    Loop,
    FunctionDefinition,
    Return,
    Expression
)
from src.errors import (
    SemanticError,
    DuplicateVariableError, 
    UndeclaredVariableError, 
    DuplicateFunctionError,
    UndeclaredFunctionError,
    IncorrectArgumentCount,
    DuplicateParameterName
)
from src.tokens import TokenType


class SemanticAnalyzer:
    """Check the semantic validity of a LOLCODE program."""

    def __init__(self):
        # Initialize the variable registry
        self.variables = set()

        # Initialize a dictionary for functions
        # Each function name should map to its parameter count
        self.functions = {}

    def analyze(self, program):
        """Analyze a LOLCODE program for semantic errors."""
        for declaration in program.declarations:
            if declaration.initial_value is not None:            
                self.check_expression(declaration.initial_value)
            
            self.declare_variable(declaration)

        for statement in program.statements:
            self.check_statement(statement)

    def declare_variable(self, declaration: VariableDeclaration):
        if declaration.name in self.variables:
            error = DuplicateVariableError(declaration.name)
            raise SemanticError(declaration.line_num, error.message)

        self.variables.add(declaration.name)

    def declare_function(self, definition: FunctionDefinition):
        if definition.name in self.functions:
            error = DuplicateFunctionError(definition.name)
            raise SemanticError(definition.line_num, error.message)

        self.functions[definition.name] = len(definition.parameters)

    def check_expression(self, expression):
        if isinstance(expression, Operand):
            self.check_operand(expression)
        elif isinstance(expression, (Operation, Concatenation)):
            for operand in expression.operands:
                self.check_expression(operand)
        elif isinstance(expression, Maek):
            self.check_expression(expression.operand)
        elif isinstance(expression, FunctionCall):
            self.check_function_call(expression)

    def check_statement(self, statement):
        if isinstance(statement, Expression):
            self.check_expression(statement)
        if isinstance(statement, Visible):
            self.check_visible(statement)
        elif isinstance(statement, Assignment):
            self.check_assignment(statement)
        elif isinstance(statement, Gimmeh):
            self.check_gimmeh(statement)
        elif isinstance(statement, TypecastAssignment):
            self.check_typecast_assignment(statement)
        elif isinstance(statement, If):
            self.check_if(statement)
        elif isinstance(statement, Switch):
            self.check_switch(statement)
        elif isinstance(statement, Loop):
            self.check_loop(statement)
        elif isinstance(statement, FunctionDefinition):
            self.check_function_definition(statement)
        elif isinstance(statement, Return):
            self.check_expression(statement.expression)

    def check_operand(self, operand: Operand):
        if operand.kind == TokenType.VARIABLE_IDENTIFIER and operand.value not in self.variables:
            error = UndeclaredVariableError(operand.value)
            raise SemanticError(operand.line_num, error.message)

    def check_switch(self, statement: Switch):
        for case in statement.cases:
            self.check_expression(case.value)

            for nested_statement in case.statements:
                self.check_statement(nested_statement)

        if statement.default is not None:
            for nested_statement in statement.default:
                self.check_statement(nested_statement)

    def check_visible(self, statement):
        for operand in statement.operands:
            self.check_expression(operand)

    def check_assignment(self, statement):
        if statement.variable not in self.variables:
            error = UndeclaredVariableError(statement.variable)
            raise SemanticError(statement.line_num, error.message)

        self.check_expression(statement.expression)

    def check_gimmeh(self, statement):
        if statement.variable not in self.variables:
            error = UndeclaredVariableError(statement.variable)
            raise SemanticError(statement.line_num, error.message)

    def check_typecast_assignment(self, statement):
        if statement.variable not in self.variables:
            error = UndeclaredVariableError(statement.variable)
            raise SemanticError(statement.line_num, error.message)

    def check_if(self, statement):
        for nested_statement in statement.ya_rly:
            self.check_statement(nested_statement)

        for branch in statement.mebbe:
            self.check_expression(branch.condition)

            for nested_statement in branch.statements:
                self.check_statement(nested_statement)

        for nested_statement in statement.no_wai:
            self.check_statement(nested_statement)

    def check_loop(self, statement: Loop):
        self.check_expression(statement.condition)

        for nested_statement in statement.statements:
            self.check_statement(nested_statement)

    def check_function_definition(self, statement: FunctionDefinition):
        """Check the semantic validity of a function definition."""

        parameters = set()
        
        # Check whether the parameter names contain duplicates.
        for parameter in statement.parameters:
            if parameter in parameters:
                error = DuplicateParameterName(statement.name, parameter)
                raise SemanticError(statement.line_num, error.message)

            parameters.add(parameter)
        
        self.declare_function(statement)
        
        # Save the current scope
        global_variables = self.variables

        try:
            # Replace scope with function parameters
            self.variables = parameters

            # Check function statements
            for nested_statement in statement.statements:
                self.check_statement(nested_statement)

        finally:
            # Restore the original scope
            self.variables = global_variables

    def check_function_call(self, expression: FunctionCall):
        function_name = expression.name

        # Check whether the function name exists in self.functions, 
        # If it does not exist: Raise SemanticError indicating an undefined function
        if function_name not in self.functions:
            error = UndeclaredFunctionError(function_name)
            raise SemanticError(expression.line_num, error.message)

        arguments = expression.arguments

        expected_argument_count = self.functions[function_name]
        actual_argument_count = len(arguments)

        # Compare expected count with the number of supplied arguments
        # If they differ: Raise SemanticError indicating incorrect argument count
        if actual_argument_count != expected_argument_count:
            error = IncorrectArgumentCount(function_name, expected_argument_count, actual_argument_count)
            raise SemanticError(expression.line_num, error.message)
        
        # Check each argument expression
        for argument in expression.arguments:
            self.check_expression(argument)