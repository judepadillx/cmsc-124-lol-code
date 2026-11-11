class UnsupportedFileError(Exception):
    """Exception raised when an unsupported file format is provided."""
    pass

class LexerError(Exception):
    """Raised when the lexer cannot tokenize the next line."""
    pass

class ParserError(Exception):
    def __init__(self, line_num, expected_token_type, found_token_type):
        super().__init__(f"Error at Line {line_num}: Expected '{getattr(expected_token_type, 'name', expected_token_type)}' but found '{getattr(found_token_type, 'name', found_token_type)}'.")
        self.line_num = line_num
        self.expected = expected_token_type
        self.found = found_token_type

class SemanticError(Exception):
    def __init__(self, line_num, message):
        super().__init__(f"Error at Line {line_num}: {message}")
        self.line_num = line_num
        self.message = message

class LolRuntimeError(Exception):
    def __init__(self, line_num, message):
        super().__init__(f"Error at Line {line_num}: {message}")
        self.line_num = line_num
        self.message = message

class DuplicateVariableError(Exception):
    def __init__(self, variable_name):
        self.message = f"'{variable_name}' has already been declared."
        self.variable_name = variable_name
        super().__init__(self.message)

class UndeclaredVariableError(Exception):
    def __init__(self, variable_name):
        self.message = f"'{variable_name}' is not declared."
        self.variable_name = variable_name
        super().__init__(self.message)