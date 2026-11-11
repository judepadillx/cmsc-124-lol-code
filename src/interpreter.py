from src.errors import DuplicateVariableError, UndeclaredVariableError

class Environment:
    def __init__(self):
        self.variables = {}
        self.it = None

    def _check_declared(self, variable_name):
        if variable_name not in self.variables:
            raise UndeclaredVariableError(variable_name)


    def declare(self, variable_name, value=None):
        if variable_name in self.variables:
            raise DuplicateVariableError(variable_name)
        
        self.variables[variable_name] = value

    def lookup(self, variable_name):
        self._check_declared(variable_name)
        return self.variables[variable_name]

    def assign(self, variable_name, value):
        self._check_declared(variable_name)
        self.variables[variable_name] = value