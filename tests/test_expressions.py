"""Unit tests for expression parsing."""

import unittest

from src.errors import ParserError
from src.lexer import tokenize
from src.parser import Parser
from src.ast_nodes import FunctionCall
from src.data_type import DataType
from src.tokens import TokenType


def parse_expression(source):
    parser = Parser(tokenize(source))
    result = parser.parse_expression()
    return result, parser


class TestArithmeticExpressions(unittest.TestCase):
    def test_sum_of(self):
        result, parser = parse_expression("SUM OF 1 AN 2")
        self.assertEqual(result.operator, "SUM OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_diff_of(self):
        result, parser = parse_expression("DIFF OF 1 AN 2")
        self.assertEqual(result.operator, "DIFF OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_produkt_of(self):
        result, parser = parse_expression("PRODUKT OF 1 AN 2")
        self.assertEqual(result.operator, "PRODUKT OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_quoshunt_of(self):
        result, parser = parse_expression("QUOSHUNT OF 1 AN 2")
        self.assertEqual(result.operator, "QUOSHUNT OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_mod_of(self):
        result, parser = parse_expression("MOD OF 1 AN 2")
        self.assertEqual(result.operator, "MOD OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_biggr_of(self):
        result, parser = parse_expression("BIGGR OF 1 AN 2")
        self.assertEqual(result.operator, "BIGGR OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_smallr_of(self):
        result, parser = parse_expression("SMALLR OF 1 AN 2")
        self.assertEqual(result.operator, "SMALLR OF")
        self.assertEqual(len(result.operands), 2)
        self.assertIsNone(parser.peek())

    def test_sum_of_requires_an(self):
        with self.assertRaises(ParserError):
            parse_expression("SUM OF 1 2")

    def test_sum_of_missing_second_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("SUM OF 1 AN")

    def test_diff_of_missing_first_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("DIFF OF AN 2")

    def test_nested_arithmetic_operations(self):
        result, parser = parse_expression("SUM OF PRODUKT OF 2 AN 3 AN 4")
        self.assertEqual(result.operator_type, TokenType.SUM_OF)
        self.assertEqual(result.operands[0].operator_type, TokenType.PRODUKT_OF)
        self.assertIsNone(parser.peek())

    def test_smoosh_cannot_be_sum_operand(self):
        with self.assertRaises(ParserError):
            parse_expression('SUM OF SMOOSH "a" AN "b" AN 1')

    def test_any_of_cannot_be_diff_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("DIFF OF 1 AN ANY OF WIN AN FAIL MKAY")


class TestBooleanExpressions(unittest.TestCase):
    def test_both_of_requires_an(self):
        with self.assertRaises(ParserError):
            parse_expression("BOTH OF WIN FAIL")

    def test_both_of(self):
        result, parser = parse_expression("BOTH OF WIN AN FAIL")
        self.assertEqual(result.operator_type, TokenType.BOTH_OF)
        self.assertIsNone(parser.peek())

    def test_either_of(self):
        result, parser = parse_expression("EITHER OF WIN AN FAIL")
        self.assertEqual(result.operator_type, TokenType.EITHER_OF)
        self.assertIsNone(parser.peek())

    def test_won_of(self):
        result, parser = parse_expression("WON OF WIN AN FAIL")
        self.assertEqual(result.operator_type, TokenType.WON_OF)
        self.assertIsNone(parser.peek())

    def test_not(self):
        result, parser = parse_expression("NOT WIN")
        self.assertEqual(result.operator_type, TokenType.NOT)
        self.assertIsNone(parser.peek())

    def test_all_of_cannot_be_both_of_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("BOTH OF ALL OF WIN AN FAIL MKAY AN WIN")


class TestComparisonExpressions(unittest.TestCase):
    def test_both_saem_requires_an(self):
        with self.assertRaises(ParserError):
            parse_expression("BOTH SAEM 1 1")

    def test_both_saem(self):
        result, parser = parse_expression("BOTH SAEM 1 AN 1")
        self.assertEqual(result.operator_type, TokenType.BOTH_SAEM)
        self.assertIsNone(parser.peek())

    def test_diffrint(self):
        result, parser = parse_expression("DIFFRINT 1 AN 2")
        self.assertEqual(result.operator_type, TokenType.DIFFRINT)
        self.assertIsNone(parser.peek())

    def test_diffrint_missing_second_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("DIFFRINT 1 AN")

    def test_comparison_with_biggr_of(self):
        result, parser = parse_expression("BOTH SAEM BIGGR OF 3 AN 2 AN 3")
        self.assertEqual(result.operator_type, TokenType.BOTH_SAEM)
        self.assertIsNone(parser.peek())

    def test_comparison_with_smallr_of(self):
        result, parser = parse_expression("BOTH SAEM 2 AN SMALLR OF 2 AN 3")
        self.assertEqual(result.operator_type, TokenType.BOTH_SAEM)
        self.assertIsNone(parser.peek())


class TestSmooshExpressions(unittest.TestCase):
    def test_smoosh_multiple_operands(self):
        result, parser = parse_expression('SMOOSH "hi" AN " " AN "there"')
        self.assertEqual(result.operator_type, TokenType.SMOOSH)
        self.assertEqual(len(result.operands), 3)
        self.assertIsNone(parser.peek())

    def test_smoosh_requires_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("SMOOSH")

    def test_any_of_rejects_smoosh_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("ANY OF SMOOSH 1 AN 2 AN WIN MKAY")


class TestMaekExpressions(unittest.TestCase):
    def test_maek_with_a(self):
        result, parser = parse_expression("MAEK 12 A NUMBR")
        self.assertEqual(result.target_type, DataType.NUMBR)
        self.assertIsNone(parser.peek())

    def test_maek_without_a(self):
        result, parser = parse_expression("MAEK 12 NUMBR")
        self.assertEqual(result.target_type, DataType.NUMBR)
        self.assertIsNone(parser.peek())

    def test_maek_requires_type(self):
        with self.assertRaises(ParserError):
            parse_expression("MAEK 12")

    def test_maek_a_requires_type(self):
        with self.assertRaises(ParserError):
            parse_expression("MAEK 12 A")


class TestAllAnyOfExpressions(unittest.TestCase):
    def test_all_of_requires_mkay(self):
        with self.assertRaises(ParserError):
            parse_expression("ALL OF WIN AN FAIL")

    def test_any_of_requires_mkay(self):
        with self.assertRaises(ParserError):
            parse_expression("ANY OF WIN AN FAIL")

    def test_all_of_multiple_operands(self):
        result, parser = parse_expression("ALL OF WIN AN FAIL MKAY")
        self.assertEqual(result.operator_type, TokenType.ALL_OF)
        self.assertIsNone(parser.peek())

    def test_any_of_multiple_operands(self):
        result, parser = parse_expression("ANY OF WIN AN FAIL AN WIN MKAY")
        self.assertEqual(result.operator_type, TokenType.ANY_OF)
        self.assertEqual(len(result.operands), 3)
        self.assertIsNone(parser.peek())

    def test_all_of_nested_boolean_operations(self):
        result, parser = parse_expression("ALL OF BOTH OF WIN AN WIN AN NOT FAIL MKAY")
        self.assertEqual(result.operator_type, TokenType.ALL_OF)
        self.assertIsNone(parser.peek())

    def test_all_of_needs_two_operands(self):
        with self.assertRaises(ParserError):
            parse_expression("ALL OF WIN MKAY")

    def test_any_of_needs_two_operands(self):
        with self.assertRaises(ParserError):
            parse_expression("ANY OF FAIL MKAY")

    def test_all_of_cannot_contain_any_of(self):
        with self.assertRaises(ParserError):
            parse_expression("ALL OF WIN AN ANY OF WIN AN FAIL MKAY MKAY")

    def test_any_of_cannot_contain_all_of(self):
        with self.assertRaises(ParserError):
            parse_expression("ANY OF ALL OF WIN AN FAIL MKAY AN WIN MKAY")

    def test_all_of_rejects_arithmetic_operand(self):
        with self.assertRaises(ParserError):
            parse_expression("ALL OF SUM OF 1 AN 2 AN WIN MKAY")


class TestFunctionCallExpressions(unittest.TestCase):
    def test_function_call_with_arguments(self):
        result, parser = parse_expression("I IZ addNum YR 1 AN YR SUM OF 2 AN 3 MKAY")
        self.assertIsInstance(result, FunctionCall)
        self.assertEqual(result.name, "addNum")
        self.assertEqual(len(result.arguments), 2)
        self.assertEqual(result.arguments[1].operator_type, TokenType.SUM_OF)
        self.assertIsNone(parser.peek())

    def test_function_call_without_arguments(self):
        result, parser = parse_expression("I IZ getValue MKAY")
        self.assertEqual(result.name, "getValue")
        self.assertEqual(result.arguments, [])
        self.assertIsNone(parser.peek())

    def test_function_call_requires_yr(self):
        with self.assertRaises(ParserError):
            parse_expression("I IZ addNum YR 1 AN 2 MKAY")

    def test_function_call_requires_mkay(self):
        with self.assertRaises(ParserError):
            parse_expression("I IZ addNum YR 1")

    def test_function_call_rejects_number_as_name(self):
        with self.assertRaises(ParserError):
            parse_expression("I IZ 123 MKAY")


class TestExpressionBoundaries(unittest.TestCase):
    def test_expression_leaves_newline_for_caller(self):
        result, parser = parse_expression("SUM OF 1 AN 2\n")
        self.assertEqual(result.operator_type, TokenType.SUM_OF)
        self.assertEqual(parser.peek().type.name, "NEWLINE")


if __name__ == "__main__":
    unittest.main()
