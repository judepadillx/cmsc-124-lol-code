from src.errors import DuplicateVariableError

class Environment:
    def __init__(self):
        self.variables = {}
        self.it = None

    def declare(self, variable_name, value=None):
        if variable_name in self.variables:
            raise DuplicateVariableError(variable_name)
        
        self.variables[variable_name] = value