class UnsupportedFileError(Exception):
    """Exception raised when an unsupported file format is provided."""
    pass

class LexerError(Exception):
    """Raised when the lexer cannot tokenize the next line."""
    pass

class ParserError(Exception):
    def __init__(self, line_num, expected, found):
        super().__init__(f"Error at Line {line_num}: Expected '{expected}' but found '{found}'.")
        self.line_num = line_num
        self.expected = expected
        self.found = found