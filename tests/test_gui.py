"""
Unit tests for the GUI helper functions.
Run with: python -m unittest -v
"""

# Imports
import unittest
from types import SimpleNamespace
from src.parser import Parser

# Creates a simple token object (name+lexeme) for testing
def make_token(token_type, lexeme):
    return SimpleNamespace(type=SimpleNamespace(name=token_type), lexeme=lexeme)


class TestBuildSymbolRows(unittest.TestCase):

    """
    [1] Tests if declared but uninitialized variables are detected correctly.
    Should add a "(not initialized)" value and an empty value type to the row.
    
    Sample case: varname = "age", value = "(not initialized)", value_type = ""
    """
    def test_declaration_without_initializer(self):
        tokens = [
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "age"),
        ]

        parser = Parser(tokens).parse_program()
        self.assertEqual(
                    parser,
                    Parser()
                )

    """
    [2] Tests if declared and initialized NUMBR variables are detected correctly.
    Should add a "(not initialized)" value and an empty value type to the row.
    
    Sample case: varname = "age", value = "20", value_type = "NUMBR_LITERAL"
    """
    def test_declaration_with_numbr_initializer(self):
        tokens = [
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "age"),
            make_token("ITZ", "ITZ"),
            make_token("NUMBR_LITERAL", "20"),
        ]

        self.assertEqual(
            build_symbol_rows(tokens),
            [("age", "20", "NUMBR_LITERAL")]
        )

    """
    [3] Tests if multiple variable declarations are detected correctly
    Should detect both initialized and uninitialized variables.

    Sample cases: age = "20", value_type = "NUMBR_LITERAL"
                  name = "(not initialized)", value_type = ""
    """
    def test_multiple_declarations(self):
        tokens = [
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "age"),
            make_token("ITZ", "ITZ"),
            make_token("NUMBR_LITERAL", "20"),
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "name"),
        ]

        self.assertEqual(
            build_symbol_rows(tokens),
            [
                ("age", "20", "NUMBR_LITERAL"),
                ("name", "(not initialized)", ""),
            ]
        )

    """
    [4] Tests if duplicate variable declarations are detected correctly.
    Should only show the first declaration of a variable.
    """
    def test_duplicate_declaration_is_shown_once(self):
        tokens = [
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "age"),
            make_token("I_HAS_A", "I HAS A"),
            make_token("VARIABLE_IDENTIFIER", "age"),
        ]

        self.assertEqual(
            build_symbol_rows(tokens),
            [("age", "(not initialized)", "")]
        )

    """
    [5] Tests if no variable declarations are detected correctly.
    Should have an empty list of rows.
    """
    def test_no_declarations(self):
        self.assertEqual(build_symbol_rows([]), [])


if __name__ == "__main__":
    unittest.main()