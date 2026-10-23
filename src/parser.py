from src.errors import ParserError

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]

        return None

    def advance(self):
        current_token = self.peek()

        if current_token is not None:
            self.pos += 1
        
        return current_token

    def expect(self, expected_token_type):
        current_token = self.peek()

        if current_token is None and len(self.tokens) > 0:
            raise ParserError(self.tokens[-1].line_num, expected_token_type, "End of Code")
        elif current_token is None and len(self.tokens) == 0:
            raise ParserError(1, "Code", "None")
        elif current_token.type != expected_token_type:
            raise ParserError(current_token.line_num, expected_token_type, current_token.type)
        
        return self.advance()