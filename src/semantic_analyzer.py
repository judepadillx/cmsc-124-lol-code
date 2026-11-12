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
    Case
)
from src.errors import SemanticError, DuplicateVariableError, UndeclaredVariableError
from src.tokens import TokenType


class SemanticAnalyzer:
    """Check the semantic validity of a LOLCODE program."""

    def __init__(self):
        self.variables = set()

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

    def check_operand(self, operand: Operand):
        if operand.kind == TokenType.VARIABLE_IDENTIFIER.name and operand.value not in self.variables:
            error = UndeclaredVariableError(operand.value)
            raise SemanticError(operand.line_num, error.message)

    def check_switch(self, statement: Switch):
        for case in statement.cases:
            self.check_expression(case.value)

            for nested_statement in case.statements:
                self.check_statement(nested_statement)
        pass
        
    def check_expression(self, expression):
        if isinstance(expression, Operand):
            self.check_operand(expression)
        elif isinstance(expression, (Operation, Concatenation)):
            for operand in expression.operands:
                self.check_expression(operand)
        elif isinstance(expression, Maek):
            self.check_expression(expression.operand)
        elif isinstance(expression, FunctionCall):
            for argument in expression.arguments:
                self.check_expression(argument)

    def check_statement(self, statement):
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
