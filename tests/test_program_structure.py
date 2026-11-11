"""Unit tests for program structure."""

import unittest

from src.errors import ParserError
from src.lexer import tokenize
from src.parser import Parser
from src.ast_nodes import Operand


def parse_program(source):
    return Parser(tokenize(source)).parse_program()

class TestProgramStructure(unittest.TestCase):
    def test_minimal_program_is_accepted(self):
        source = "HAI\nWAZZUP\nBUHBYE\nKTHXBYE\n"
        result = parse_program(source)
        self.assertIsNotNone(result)

    def test_missing_hai_is_rejected(self):
        source = 'VISIBLE "hi"\nKTHXBYE\n'
        with self.assertRaises(ParserError):
            parse_program(source)

    def test_missing_kthxbye_is_rejected(self):
        source = "HAI\nWAZZUP\nBUHBYE\n"
        with self.assertRaises(ParserError):
            parse_program(source)

    def test_missing_buhbye_is_rejected(self):
        source = "HAI\nWAZZUP\nKTHXBYE\n"
        with self.assertRaises(ParserError):
            parse_program(source)

    def test_statement_after_kthxbye_is_rejected(self):
        source = 'HAI\nWAZZUP\nBUHBYE\nKTHXBYE\nVISIBLE "hi"\n'
        with self.assertRaises(ParserError):
            parse_program(source)

    def test_multiple_newline_is_accepted(self):
        source = "\n\n\n\nHAI\n\n\nWAZZUP\n\n\nBUHBYE\n\n\nKTHXBYE\n\n\n"
        result = parse_program(source)
        self.assertIsNotNone(result)

class TestDeclaration(unittest.TestCase):
    def test_simple_declaration_is_accepted(self):
        source = "HAI\nWAZZUP\nI HAS A x\nBUHBYE\nKTHXBYE\n"
        result = parse_program(source)
        declaration = result.declarations[0]
        
        self.assertEqual(len(result.declarations), 1)
        self.assertEqual(declaration.name, "x")
        self.assertIsNone(declaration.initial_value)

    def test_simple_declaration_with_value_is_accepted(self):
        source = "HAI\nWAZZUP\nI HAS A x ITZ 5\nBUHBYE\nKTHXBYE\n"
        result = parse_program(source)
        declaration = result.declarations[0]
                
        self.assertEqual(len(result.declarations), 1)
        self.assertEqual(declaration.name, "x")
        self.assertEqual(declaration.initial_value, Operand(line_num=3, kind='NUMBR_LITERAL', value='5'))

    def test_no_variable_declaration_is_rejected(self):
        source = "HAI\nWAZZUP\nI HAS A\nBUHBYE\nKTHXBYE\n"
        with self.assertRaises(ParserError):
            parse_program(source)


if __name__ == "__main__":
    unittest.main()