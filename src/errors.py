class LexerError(Exception):
    """Raised when the lexer cannot tokenize the next line."""
    pass

class UnsupportedFileError(Exception):
    """Exception raised when an unsupported file format is provided."""
    pass