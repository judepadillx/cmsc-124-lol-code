from __future__ import annotations
from dataclasses import dataclass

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
    Switch,
    Loop,
    Break,
    FunctionDefinition,
    Return,
    Expression,
    Statement,
    Program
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

    def __init__(self) -> None:
        # Initialize the variable registry
        self.variables: set[str] = set()

        # Initialize the function registry.
        # Each function name maps to its FunctionInfo.
        self.functions: FunctionRegistry = FunctionRegistry()

        # Track whether the analyzer is currently checking a function
        self.inside_function = False

        # Track the number of enclosing loops and switches
        self.control_structure_depth = 0

    def analyze(self, program: Program) -> None:
        """Analyze a LOLCODE program for semantic errors."""

        # Register all top-level function definitions first
        for statement in program.statements:
            if isinstance(statement, FunctionDefinition):
                try:
                    self.functions.declare(statement)
                except DuplicateFunctionError as error:
                    raise SemanticError(statement.line_num, error.message)

        # Check variable declarations
        for declaration in program.declarations:
            if declaration.initial_value is not None:            
                self.check_expression(declaration.initial_value, self.functions)
            
            self.declare_variable(declaration)

        # Validate all statements after function registration
        for statement in program.statements:
            self.check_statement(statement, self.functions)

    def declare_variable(self, declaration: VariableDeclaration) -> None:
        if declaration.name in self.variables:
            error = DuplicateVariableError(declaration.name)
            raise SemanticError(declaration.line_num, error.message)

        self.variables.add(declaration.name)

    def check_variable_exists(self, variable_name: str, line_num: int) -> None:
        if variable_name == "IT":
            return
    
        if variable_name not in self.variables:
            error = UndeclaredVariableError(variable_name)
            raise SemanticError(line_num, error.message)

    def check_expression(self, expression: Expression, current_registry: FunctionRegistry) -> None:
        if isinstance(expression, Operand):
            self.check_operand(expression)
        elif isinstance(expression, (Operation, Concatenation)):
            for operand in expression.operands:
                self.check_expression(operand, current_registry)
        elif isinstance(expression, Maek):
            self.check_expression(expression.operand, current_registry)
        elif isinstance(expression, FunctionCall):
            self.check_function_call(expression,  current_registry)

    def check_statement(self, statement: Statement, current_registry: FunctionRegistry) -> None:
        if isinstance(statement, Expression):
            self.check_expression(statement, current_registry)
        elif isinstance(statement, Visible):
            self.check_visible(statement, current_registry)
        elif isinstance(statement, Assignment):
            self.check_assignment(statement, current_registry)
        elif isinstance(statement, Gimmeh):
            self.check_gimmeh(statement)
        elif isinstance(statement, TypecastAssignment):
            self.check_typecast_assignment(statement)
        elif isinstance(statement, If):
            self.check_if(statement, current_registry)
        elif isinstance(statement, Switch):
            self.check_switch(statement, current_registry)
        elif isinstance(statement, Loop):
            self.check_loop(statement, current_registry)
        elif isinstance(statement, FunctionDefinition):
            self.check_function_definition(statement, current_registry)
        elif isinstance(statement, Break):
            self.check_break(statement)
        elif isinstance(statement, Return):
            self.check_return(statement, current_registry)

    def check_break(self, statement: Break) -> None:
        """Check whether GTFO is used in a valid control structure."""

        if self.control_structure_depth == 0 and not self.inside_function:
            raise SemanticError(
                statement.line_num,
                "GTFO must be inside a loop, switch, or function."
            )


    def check_return(
        self, statement: Return, current_registry: FunctionRegistry) -> None:
        """Check whether FOUND YR is used inside a function."""

        if not self.inside_function:
            raise SemanticError(
                statement.line_num,
                "FOUND YR must be inside a function."
            )

        self.check_expression(statement.expression, current_registry)

    def check_operand(self, operand: Operand) -> None:
        if operand.kind == TokenType.VARIABLE_IDENTIFIER:
            self.check_variable_exists(operand.value, operand.line_num)

    def check_switch(self, statement: Switch, current_registry: FunctionRegistry) -> None:
        self.control_structure_depth += 1

        try:
            for case in statement.cases:
                self.check_expression(case.value, current_registry)

                for nested_statement in case.statements:
                    self.check_statement(nested_statement, current_registry)

            if statement.default is not None:
                for nested_statement in statement.default:
                    self.check_statement(nested_statement, current_registry)
        finally:
            self.control_structure_depth -= 1

    def check_visible(self, statement: Visible, current_registry: FunctionRegistry) -> None:
        for operand in statement.operands:
            self.check_expression(operand, current_registry)

    def check_assignment(self, statement: Assignment, current_registry: FunctionRegistry) -> None:
        self.check_variable_exists(statement.variable, statement.line_num)

        self.check_expression(statement.expression, current_registry)

    def check_gimmeh(self, statement: Gimmeh) -> None:
        self.check_variable_exists(statement.variable, statement.line_num)

    def check_typecast_assignment(self, statement: TypecastAssignment) -> None:
        self.check_variable_exists(statement.variable, statement.line_num)

    def check_if(self, statement: If, current_registry: FunctionRegistry) -> None:
        for nested_statement in statement.ya_rly:
            self.check_statement(nested_statement, current_registry)

        for branch in statement.mebbe:
            self.check_expression(branch.condition, current_registry)

            for nested_statement in branch.statements:
                self.check_statement(nested_statement, current_registry)

        for nested_statement in statement.no_wai:
            self.check_statement(nested_statement, current_registry)

    def check_loop(self, statement: Loop, current_registry: FunctionRegistry) -> None:
        if statement.condition is not None:
            self.check_expression(statement.condition, current_registry)

        self.control_structure_depth += 1

        try:
            for nested_statement in statement.statements:
                self.check_statement(nested_statement, current_registry)
        finally:
            self.control_structure_depth -= 1

    def check_function_definition(self, statement: FunctionDefinition, current_registry: FunctionRegistry) -> None:
        """Check the semantic validity of a function definition."""

        parameters: set[str] = set()
        
        # Check whether the parameter names contain duplicates.
        for parameter in statement.parameters:
            if parameter in parameters:
                error = DuplicateParameterName(statement.name, parameter)
                raise SemanticError(statement.line_num, error.message)

            parameters.add(parameter)

        # Retrieve the function if it was already registered.
        function_info = current_registry.get(statement.name)

        # Register it if it has not been registered yet.
        if function_info is None:
            try:
                function_info = current_registry.declare(statement)
            except DuplicateFunctionError as error:
                raise SemanticError(statement.line_num, error.message)
        
        nested_registry = function_info.nested_registry

        # Register all nested functions before validating the function body.
        for nested_statement in statement.statements:
            if isinstance(nested_statement, FunctionDefinition):
                try:
                    nested_registry.declare(nested_statement)
                except DuplicateFunctionError as error:
                    raise SemanticError(nested_statement.line_num, error.message)
        
        # Save the current scope
        previous_scope_variables: set[str] = self.variables
        previous_inside_function = self.inside_function

        try:
            # Replace scope with function parameters
            self.variables = parameters
            self.inside_function = True

            # Validate function statements
            for nested_statement in statement.statements:
                self.check_statement(nested_statement, nested_registry)

        finally:
            # Restore the original scope
            self.variables = previous_scope_variables
            self.inside_function = previous_inside_function

    def check_function_call(self, expression: FunctionCall, current_registry: FunctionRegistry) -> None:
        function_name = expression.name

        # Search the current and enclosing registries.
        function_info = current_registry.find(function_name)

        if function_info is None:
            error = UndeclaredFunctionError(function_name)
            raise SemanticError(expression.line_num, error.message)

        arguments = expression.arguments

        expected_argument_count = function_info.parameter_count
        actual_argument_count = len(arguments)

        # Compare expected count with the number of supplied arguments
        # If they differ: Raise SemanticError indicating incorrect argument count
        if actual_argument_count != expected_argument_count:
            error = IncorrectArgumentCount(function_name, expected_argument_count, actual_argument_count)
            raise SemanticError(expression.line_num, error.message)
        
        # Check each argument expression
        for argument in expression.arguments:
            self.check_expression(argument, current_registry)

class FunctionRegistry:
    """Manage function information across nested scopes."""

    def __init__(self, parent: FunctionRegistry | None = None) -> None:
        self.functions: dict[str, FunctionInfo] = {}
        self.parent: FunctionRegistry | None = parent

    def declare(self, definition: FunctionDefinition) -> FunctionInfo:
        if self.get(definition.name) is not None:
            raise DuplicateFunctionError(definition.name)

        nested_registry = FunctionRegistry(parent=self)
        function_info = FunctionInfo(
            parameter_count=len(definition.parameters),
            nested_registry=nested_registry
        )

        self.functions[definition.name] = function_info 

        return function_info

    def get(self, name: str) -> FunctionInfo | None:
        return self.functions.get(name)
    
    def find(self, name: str) -> FunctionInfo | None:
        """Find a function in this registry or its enclosing registries."""

        func = self.get(name)
        
        if func is not None:
            return func

        if self.parent is not None:
            return self.parent.find(name)

        return None

@dataclass(slots=True, frozen=True)
class FunctionInfo:
    """Store a function's parameter count and nested function registry."""

    parameter_count: int
    nested_registry: FunctionRegistry