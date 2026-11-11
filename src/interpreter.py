from src.errors import DuplicateVariableError, UndeclaredVariableError
from src.ast_nodes import Program, Visible, Assignment, Gimmeh


class Environment:
    """Manages variable declarations, values, and lookups during execution."""

    def __init__(self):
        self.variables = {}
        self.it = None

    def declare(self, variable_name, value=None):
        """Initialize an empty variable environment and the implicit IT variable."""
        if variable_name in self.variables:
            raise DuplicateVariableError(variable_name)
        
        self.variables[variable_name] = value

    def _check_declared(self, variable_name):
        """Check whether a variable has been declared.

        Args:
            variable_name (str): Name of the variable to check.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """

        if variable_name not in self.variables:
            raise UndeclaredVariableError(variable_name)
        
    def lookup(self, variable_name):
        """Retrieve the current value of a declared variable.

        Args:
            variable_name (str): Name of the variable to retrieve.

        Returns:
            The current value of the variable, or None if it is uninitialized.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        return self.variables[variable_name]

    def assign(self, variable_name, value):
        """Update the value of an existing variable.

        Args:
            variable_name (str): Name of the variable to update.
            value: New value to assign to the variable.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        self.variables[variable_name] = value

class Interpreter:
    def __init__(self, write, read):
        """
        Args:
            write: Callback for displaying program output
            read: Callback for receiving user input
        """
        self.write = write
        self.read = read
        self.environment = Environment()
        self.dispatch_table = {
            Visible: self.execute_visible,
            Assignment: self.execute_assignment,
            Gimmeh: self.execute_gimmeh,
        }

    def execute(self, program):
        for declaration in program.declarations:
            self.environment.declare(declaration.name, declaration.initial_value)

        for statement in program.statements:
            self.execute_statement(statement)

    def evaluate(self, expression):
        pass
    
    def execute_visible(self, node):
        output_parts = []

        for operand in node.operands:
            value = self.evaluate(operand)

            output_parts.append(str(value))

        output = "".join(output_parts)
        self.write(output)

    def execute_assignment(self, node):
        value = self.evaluate(node.expression)
        self.environment.assign(node.variable, value)

    def execute_gimmeh(self, node):
        value = self.read()
        self.environment.assign(node.variable, value)

    def execute_statement(self, node):
        handler = self.dispatch_table.get(type(node))

        if handler is not None:
            handler(node)
        else:
            raise NotImplementedError(f"'{type(node).__name__}' is not yet implemented.")