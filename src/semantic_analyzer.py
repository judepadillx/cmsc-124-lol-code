from src.ast_nodes import VariableDeclaration, Operand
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
                self.check_operand(declaration.initial_value)
            
            self.declare_variable(declaration)

    def declare_variable(self, declaration: VariableDeclaration):
        if declaration.name in self.variables:
            error = DuplicateVariableError(declaration.name)
            raise SemanticError(declaration.line_num, error.message)

        self.variables.add(declaration.name)

    def check_operand(self, operand: Operand):
        if operand.kind == TokenType.VARIABLE_IDENTIFIER.name and operand.value not in self.variables:
            error = UndeclaredVariableError(operand.value)
            raise SemanticError(operand.line_num, error.message)