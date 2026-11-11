from src.errors import DuplicateVariableError, UndeclaredVariableError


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
        """Declare a new variable in the environment.

        Args:
            variable_name (str): Name of the variable to declare.
            value: Initial value of the variable. Defaults to None (NOOB).

        Raises:
            DuplicateVariableError: If the variable has already been declared.
        """
        if variable_name not in self.variables:
            raise UndeclaredVariableError(variable_name)
        
    def lookup(self, variable_name):
        """Check whether a variable has been declared.

        Args:
            variable_name (str): Name of the variable to check.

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