class UnsupportedFileError(Exception):
    """Exception raised when an unsupported file format is provided."""
    pass

class LexerError(Exception):
    def __init__(self, line_num, message):
        super().__init__(f"Me fownd oopsies at Layn {line_num} (>.<): {message}")
        self.line_num = line_num
        self.message = message
    pass

class ParserError(Exception):
    def __init__(self, line_num, expected_token_type, found_token_type):
        super().__init__(f"Me fownd oopsies at Layn {line_num} (>.<): Expected '{getattr(expected_token_type, 'name', expected_token_type)}' but found '{getattr(found_token_type, 'name', found_token_type)}'.")
        self.line_num = line_num
        self.expected = expected_token_type
        self.found = found_token_type

class SemanticError(Exception):
    def __init__(self, line_num, message):
        super().__init__(f"Me fownd oopsies at Layn {line_num} (>.<): {message}")
        self.line_num = line_num
        self.message = message

class LolRuntimeError(Exception):
    def __init__(self, line_num, message):
        super().__init__(f"Me fownd oopsies at Layn {line_num} (>.<): {message}")
        self.line_num = line_num
        self.message = message

class DuplicateVariableError(Exception):
    def __init__(self, variable_name):
        self.message = f"Variable '{variable_name}' has already been declared."
        self.variable_name = variable_name
        super().__init__(self.message)
    
class UndeclaredVariableError(Exception):
    def __init__(self, variable_name):
        self.message = f"Variable '{variable_name}' is not declared."
        self.variable_name = variable_name
        super().__init__(self.message)

class DuplicateFunctionError(Exception):
    def __init__(self, function_name):
            self.message = f"Function '{function_name}' has already been declared."
            super().__init__(self.message)

            self.function_name = function_name
            
class UndeclaredFunctionError(Exception):
    def __init__(self, function_name):
        self.message = f"Function '{function_name}' is not declared."
        super().__init__(self.message)

        self.function_name = function_name

class IncorrectArgumentCount(Exception):
    def __init__(self, function_name:str, expected_argument_count:int, actual_argument_count:int):
        self.message = f"Function '{function_name}' requires {expected_argument_count} arguments but found {actual_argument_count}."
        super().__init__(self.message)

        self.function_name = function_name
        self.expected_argument_count = expected_argument_count
        self.actual_argument_count = actual_argument_count

class DuplicateParameterName(Exception):
    def __init__(self, function_name:str, parameter_name:str):
        self.message = f"Function '{function_name}' has multipile instances of '{parameter_name}' parameter."
        super().__init__(self.message)

        self.function_name = function_name
        self.parameter_name = parameter_name
