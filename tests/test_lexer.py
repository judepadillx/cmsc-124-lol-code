
import unittest

from src.lexer import tokenize
from src.errors import LexerError
from src.tokens import TokenType


class TestLexer(unittest.TestCase):
    # Basic tokenization
    def test_basic_program(self):
        code = (
            "HAI\n"
            "WAZZUP\n"
            "BUHBYE\n"
            "VISIBLE \"Hello\"\n"
            "KTHXBYE\n"
        )

        tokens = tokenize(code)

        self.assertEqual(tokens[0].type, TokenType.HAI)
        self.assertEqual(tokens[1].type, TokenType.NEWLINE)
        self.assertEqual(tokens[2].type, TokenType.WAZZUP)
        self.assertEqual(tokens[4].type, TokenType.BUHBYE)
        self.assertEqual(tokens[6].type, TokenType.VISIBLE)
        self.assertEqual(tokens[7].type, TokenType.YARN_LITERAL)
        self.assertEqual(tokens[9].type, TokenType.KTHXBYE)

    def test_variable_declaration(self):
        code = "I HAS A score ITZ 10"

        tokens = tokenize(code)

        expected = [
            TokenType.I_HAS_A,
            TokenType.VARIABLE_IDENTIFIER,
            TokenType.ITZ,
            TokenType.NUMBR_LITERAL,
        ]

        self.assertEqual(
            [token.type for token in tokens],
            expected
        )

    def test_arithmetic_expression(self):
        code = "SUM OF 10 AN 20"

        tokens = tokenize(code)

        expected = [
            TokenType.SUM_OF,
            TokenType.NUMBR_LITERAL,
            TokenType.AN,
            TokenType.NUMBR_LITERAL,
        ]

        self.assertEqual(
            [token.type for token in tokens],
            expected
        )

    # Literals
    def test_numbr_literal(self):
        tokens = tokenize("-25")

        self.assertEqual(tokens[0].type, TokenType.NUMBR_LITERAL)
        self.assertEqual(tokens[0].lexeme, "-25")

    def test_numbar_literal(self):
        tokens = tokenize("-12.75")

        self.assertEqual(tokens[0].type, TokenType.NUMBAR_LITERAL)
        self.assertEqual(tokens[0].lexeme, "-12.75")

    def test_troof_literals(self):
        tokens = tokenize("WIN FAIL")

        self.assertEqual(
            [token.type for token in tokens],
            [
                TokenType.TROOF_LITERAL,
                TokenType.TROOF_LITERAL,
            ]
        )

    def test_yarn_literal_preserves_spaces(self):
        tokens = tokenize('"Hello World"')

        self.assertEqual(tokens[0].type, TokenType.YARN_LITERAL)
        self.assertEqual(tokens[0].lexeme, '"Hello World"')

    def test_type_literals(self):
        tokens = tokenize("NOOB NUMBR NUMBAR YARN TROOF")

        self.assertTrue(
            all(token.type == TokenType.TYPE_LITERAL for token in tokens)
        )

    # Identifiers and keywords
    def test_valid_identifier(self):
        tokens = tokenize("my_var123")

        self.assertEqual(
            tokens[0].type,
            TokenType.VARIABLE_IDENTIFIER
        )

    def test_keyword_is_not_identifier(self):
        tokens = tokenize("VISIBLE")

        self.assertEqual(tokens[0].type, TokenType.VISIBLE)

    def test_identifier_similar_to_keyword(self):
        tokens = tokenize("VISIBLE123")

        self.assertEqual(
            tokens[0].type,
            TokenType.VARIABLE_IDENTIFIER
        )

    # Comments
    def test_single_line_comment(self):
        code = (
            "VISIBLE \"Hello\" BTW This is a comment\n"
            "VISIBLE \"World\""
        )

        tokens = tokenize(code)

        self.assertEqual(
            [token.type for token in tokens],
            [
                TokenType.VISIBLE,
                TokenType.YARN_LITERAL,
                TokenType.NEWLINE,
                TokenType.VISIBLE,
                TokenType.YARN_LITERAL,
            ]
        )

    def test_multiline_comment(self):
        code = (
            "OBTW\n"
            "This is a comment.\n"
            "Another comment line.\n"
            "TLDR\n"
            "VISIBLE \"Hello\""
        )

        tokens = tokenize(code)

        self.assertEqual(
            [token.type for token in tokens],
            [
                TokenType.NEWLINE,
                TokenType.VISIBLE,
                TokenType.YARN_LITERAL,
            ]
        )

    def test_multiline_comment_with_inline_btw(self):
        code = (
            "OBTW BTW Starting comment\n"
            "This is a comment.\n"
            "TLDR\n"
            "VISIBLE \"Hello\""
        )

        tokens = tokenize(code)

        self.assertEqual(
            tokens[-2].type,
            TokenType.VISIBLE
        )

    def test_multiline_comment_after_statement_is_invalid(self):
        code = (
            "VISIBLE \"Hello\" OBTW Invalid placement\n"
            "TLDR"
        )

        with self.assertRaises(LexerError) as context:
            tokenize(code)

        self.assertEqual(context.exception.line_num, 1)

    def test_unexpected_tldr(self):
        with self.assertRaises(LexerError) as context:
            tokenize("TLDR")

        self.assertEqual(context.exception.line_num, 1)
        self.assertIn("Unexpected TLDR", context.exception.message)

    def test_missing_tldr(self):
        code = (
            "OBTW\n"
            "This comment never ends."
        )

        with self.assertRaises(LexerError) as context:
            tokenize(code)

        self.assertIn("Missing TLDR", context.exception.message)

    def test_invalid_tldr_content(self):
        code = (
            "OBTW\n"
            "Comment\n"
            "TLDR VISIBLE \"Hello\""
        )

        with self.assertRaises(LexerError) as context:
            tokenize(code)

        self.assertIn("Invalid TLDR", context.exception.message)

    # Line numbers
    def test_line_numbers(self):
        code = (
            "HAI\n"
            "VISIBLE \"First\"\n"
            "VISIBLE \"Second\"\n"
            "KTHXBYE"
        )

        tokens = tokenize(code)

        visible_tokens = [
            token for token in tokens
            if token.type == TokenType.VISIBLE
        ]

        self.assertEqual(
            [token.line_num for token in visible_tokens],
            [2, 3]
        )

    def test_line_numbers_after_multiline_comment(self):
        code = (
            "HAI\n"
            "OBTW\n"
            "Comment line 1\n"
            "Comment line 2\n"
            "TLDR\n"
            "VISIBLE \"Hello\"\n"
            "KTHXBYE"
        )

        tokens = tokenize(code)

        visible_token = next(
            token for token in tokens
            if token.type == TokenType.VISIBLE
        )

        self.assertEqual(visible_token.line_num, 6)

    # Invalid tokens
    def test_invalid_identifier(self):
        with self.assertRaises(LexerError):
            tokenize("my-var")

    def test_positive_number_with_plus_sign(self):
        with self.assertRaises(LexerError):
            tokenize("+10")

    def test_invalid_character(self):
        with self.assertRaises(LexerError):
            tokenize("@")

    def test_unterminated_yarn(self):
        with self.assertRaises(LexerError):
            tokenize('"Hello World')


    # Additional edge cases
    def test_windows_style_line_endings(self):
        code = (
            "HAI\r\n"
            "VISIBLE \"Hello\"\r\n"
            "KTHXBYE"
        )

        tokens = tokenize(code)

        visible_token = next(
            token for token in tokens
            if token.type == TokenType.VISIBLE
        )

        self.assertEqual(visible_token.line_num, 2)

    def test_empty_source(self):
        tokens = tokenize("")

        self.assertEqual(tokens, [])

    def test_multiple_blank_lines(self):
        code = (
            "HAI\n"
            "\n"
            "\n"
            "VISIBLE \"Hello\"\n"
            "\n"
            "KTHXBYE"
        )

        tokens = tokenize(code)

        visible_token = next(
            token for token in tokens
            if token.type == TokenType.VISIBLE
        )

        self.assertEqual(visible_token.line_num, 4)

    def test_comment_at_end_of_file(self):
        code = (
            "VISIBLE \"Hello\"\n"
            "BTW This is the final comment."
        )

        tokens = tokenize(code)

        self.assertEqual(
            [token.type for token in tokens],
            [
                TokenType.VISIBLE,
                TokenType.YARN_LITERAL,
                TokenType.NEWLINE,
            ]
        )

    def test_identifier_with_underscores_and_numbers(self):
        identifiers = [
            "my_variable",
            "variable123",
            "my_var_123",
            "x1",
            "ABC_123",
        ]

        for identifier in identifiers:
            with self.subTest(identifier=identifier):
                tokens = tokenize(identifier)

                self.assertEqual(len(tokens), 1)
                self.assertEqual(
                    tokens[0].type,
                    TokenType.VARIABLE_IDENTIFIER
                )
                self.assertEqual(
                    tokens[0].lexeme,
                    identifier
                )

    def test_invalid_numeric_formats(self):
        invalid_numbers = [
            "10.",
            ".10",
            "+10",
        ]

        for number in invalid_numbers:
            with self.subTest(number=number):
                with self.assertRaises(LexerError):
                    tokenize(number)

if __name__ == "__main__":
    unittest.main()
