"""
Unit tests for the Parser skeleton (peek, advance, expect).
Run from the repo root with: python -m unittest discover -s tests -t .
"""

import unittest

from src.errors import ParserError
from src.lexer import Token, TokenType
from src.parser import Parser


def make_tokens():
    """Build the tokens for 'HAI\\nKTHXBYE' by hand, so these tests do not
    depend on the lexer."""
    return [
        Token(TokenType.HAI, "HAI", 1),
        Token(TokenType.NEWLINE, "", 1),
        Token(TokenType.KTHXBYE, "KTHXBYE", 2),
    ]


class TestParserPeek(unittest.TestCase):
    def test_peek_returns_current_token_without_moving(self):
        tokens = make_tokens()
        parser = Parser(tokens)

        self.assertEqual(parser.peek(), tokens[0])
        self.assertEqual(parser.peek(), tokens[0])
        self.assertEqual(parser.pos, 0)

    def test_peek_returns_none_when_no_tokens_are_left(self):
        parser = Parser(make_tokens())
        parser.pos = 3

        self.assertIsNone(parser.peek())

    def test_peek_returns_none_for_empty_token_list(self):
        self.assertIsNone(Parser([]).peek())


class TestParserAdvance(unittest.TestCase):
    def test_advance_returns_tokens_in_order_then_none(self):
        tokens = make_tokens()
        parser = Parser(tokens)

        self.assertEqual(parser.advance(), tokens[0])
        self.assertEqual(parser.advance(), tokens[1])
        self.assertEqual(parser.advance(), tokens[2])
        self.assertIsNone(parser.advance())

    def test_advance_stops_moving_at_the_end(self):
        parser = Parser(make_tokens())

        for _ in range(5):
            parser.advance()

        self.assertEqual(parser.pos, 3)


class TestParserExpect(unittest.TestCase):
    def test_expect_correct_type_returns_token_and_advances(self):
        tokens = make_tokens()
        parser = Parser(tokens)

        self.assertEqual(parser.expect(TokenType.HAI), tokens[0])
        self.assertEqual(parser.pos, 1)

    def test_expect_wrong_type_raises_parser_error(self):
        parser = Parser(make_tokens())

        with self.assertRaises(ParserError) as context:
            parser.expect(TokenType.KTHXBYE)

        self.assertEqual(context.exception.line_num, 1)

    def test_expect_wrong_type_does_not_move(self):
        parser = Parser(make_tokens())

        with self.assertRaises(ParserError):
            parser.expect(TokenType.KTHXBYE)

        self.assertEqual(parser.pos, 0)

    def test_expect_at_end_of_tokens_raises_parser_error(self):
        tokens = [Token(TokenType.HAI, "HAI", 1)]
        parser = Parser(tokens)
        parser.expect(TokenType.HAI)

        with self.assertRaises(ParserError) as context:
            parser.expect(TokenType.KTHXBYE)

        self.assertEqual(context.exception.line_num, 1)

    def test_expect_on_empty_token_list_raises_parser_error(self):
        parser = Parser([])

        with self.assertRaises(ParserError) as context:
            parser.expect(TokenType.HAI)

        self.assertEqual(context.exception.line_num, 1)


if __name__ == "__main__":
    unittest.main()