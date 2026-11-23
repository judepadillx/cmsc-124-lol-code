"""Tests for LOLCODE values, expression evaluation, and typecasting."""

import unittest

from src.errors import LolRuntimeError, UndeclaredVariableError
from src.interpreter import Interpreter
from src.lexer import tokenize
from src.parser import Parser
from src.tokens import TokenType
from src.values import (
    DataType,
    cast_to_numbar,
    cast_to_numbr,
    cast_to_number,
    cast_to_troof,
    cast_to_yarn,
    cast_value,
    comparison_equal,
    literal_value,
)


def make_interpreter(input_text=""):
    output = []
    interpreter = Interpreter(output.append, lambda: input_text)
    return interpreter, output


def evaluate(source):
    """Evaluate one expression using the real lexer and parser."""
    interpreter, _ = make_interpreter()
    expression = Parser(tokenize(source)).parse_expression()
    return interpreter.evaluate(expression)


def run_program(statements, declarations="", input_text=""):
    """Run a small complete LOLCODE program through every stage."""
    source = "HAI\nWAZZUP\n" + declarations + "BUHBYE\n" + statements + "KTHXBYE\n"
    program = Parser(tokenize(source)).parse_program()
    interpreter, output = make_interpreter(input_text)
    interpreter.execute(program)
    return interpreter, output


class TestValueHelpers(unittest.TestCase):
    def test_literal_numbr(self):
        self.assertEqual(literal_value(TokenType.NUMBR_LITERAL, "-17"), -17)

    def test_literal_numbar(self):
        self.assertEqual(literal_value(TokenType.NUMBAR_LITERAL, "3.14"), 3.14)

    def test_literal_yarn_removes_quotes(self):
        self.assertEqual(literal_value(TokenType.YARN_LITERAL, '"hello"'), "hello")

    def test_literal_troof(self):
        self.assertIs(literal_value(TokenType.TROOF_LITERAL, "WIN"), True)
        self.assertIs(literal_value(TokenType.TROOF_LITERAL, "FAIL"), False)

    def test_cast_troof_from_noob(self):
        self.assertIs(cast_to_troof(None), False)

    def test_cast_troof_from_numbers(self):
        self.assertIs(cast_to_troof(0), False)
        self.assertIs(cast_to_troof(0.0), False)
        self.assertIs(cast_to_troof(-2), True)
        self.assertIs(cast_to_troof(3.5), True)

    def test_cast_troof_from_yarn(self):
        self.assertIs(cast_to_troof(""), False)
        self.assertIs(cast_to_troof("0"), True)

    def test_cast_yarn_from_troof(self):
        self.assertEqual(cast_to_yarn(True), "WIN")
        self.assertEqual(cast_to_yarn(False), "FAIL")

    def test_cast_yarn_from_numbr(self):
        self.assertEqual(cast_to_yarn(-17), "-17")

    def test_cast_yarn_from_numbar_truncates(self):
        self.assertEqual(cast_to_yarn(3.149), "3.14")
        self.assertEqual(cast_to_yarn(-3.149), "-3.14")
        self.assertEqual(cast_to_yarn(2.8), "2.8")

    def test_cast_yarn_from_numbar_keeps_decimal(self):
        self.assertEqual(cast_to_yarn(17.0), "17.0")
        self.assertEqual(cast_to_yarn(0.0), "0.0")

    def test_implicit_yarn_from_noob_fails(self):
        with self.assertRaises(LolRuntimeError):
            cast_to_yarn(None, 12)

    def test_explicit_noob_to_yarn(self):
        self.assertEqual(cast_value(None, DataType.YARN), "")

    def test_explicit_noob_to_numbers(self):
        self.assertEqual(cast_value(None, DataType.NUMBR), 0)
        self.assertEqual(cast_value(None, DataType.NUMBAR), 0.0)

    def test_implicit_noob_to_number_fails(self):
        with self.assertRaises(LolRuntimeError):
            cast_to_number(None, 7)

    def test_numeric_troof_conversion(self):
        self.assertEqual(cast_to_number(True), 1)
        self.assertEqual(cast_to_number(False), 0)

    def test_numeric_yarn_conversion(self):
        self.assertEqual(cast_to_number("-12"), -12)
        self.assertIsInstance(cast_to_number("-12"), int)
        self.assertEqual(cast_to_number("3.25"), 3.25)
        self.assertIsInstance(cast_to_number("3.25"), float)
        self.assertEqual(cast_to_number(".5"), 0.5)
        self.assertEqual(cast_to_number("3."), 3.0)

    def test_numeric_yarn_invalid_values(self):
        for text in ("", "hello", "2 3", "--2", "1.2.3", "+2", "1e3"):
            with self.subTest(text=text):
                with self.assertRaises(LolRuntimeError):
                    cast_to_number(text, 10)

    def test_cast_numbr_from_numbar(self):
        self.assertEqual(cast_to_numbr(3.9), 3)
        self.assertEqual(cast_to_numbr(-3.9), -3)

    def test_cast_numbr_from_decimal_yarn(self):
        self.assertEqual(cast_to_numbr("-3.9"), -3)

    def test_cast_numbar_from_integer(self):
        self.assertEqual(cast_to_numbar(17), 17.0)
        self.assertIsInstance(cast_to_numbar(17), float)

    def test_invalid_numeric_cast_reports_line(self):
        with self.assertRaises(LolRuntimeError) as error:
            cast_value("not a number", DataType.NUMBR, 23)
        self.assertEqual(error.exception.line_num, 23)

    def test_compare_does_not_treat_win_as_one(self):
        self.assertFalse(comparison_equal(True, 1))
        self.assertFalse(comparison_equal(False, 0))

    def test_compare_numerical_types(self):
        self.assertTrue(comparison_equal(1, 1.0))
        self.assertFalse(comparison_equal("1", 1))
        self.assertTrue(comparison_equal(None, None))


class TestM2Expressions(unittest.TestCase):
    def test_operand_literal(self):
        self.assertEqual(evaluate("-7"), -7)
        self.assertEqual(evaluate('"hi"'), "hi")
        self.assertIs(evaluate("WIN"), True)

    def test_variable_lookup(self):
        interpreter, _ = make_interpreter()
        interpreter.environment.declare("x", 15)
        operand = Parser(tokenize("x")).parse_expression()
        self.assertEqual(interpreter.evaluate(operand), 15)

    def test_undeclared_variable(self):
        interpreter, _ = make_interpreter()
        operand = Parser(tokenize("missing")).parse_expression()
        with self.assertRaises(UndeclaredVariableError):
            interpreter.evaluate(operand)

    def test_seven_arithmetic_operations(self):
        examples = {
            "SUM OF 5 AN 3": 8,
            "DIFF OF 5 AN 3": 2,
            "PRODUKT OF 5 AN 3": 15,
            "QUOSHUNT OF 7 AN 2": 3,
            "MOD OF 7 AN 3": 1,
            "BIGGR OF 5 AN 3": 5,
            "SMALLR OF 5 AN 3": 3,
        }
        for expression, expected in examples.items():
            with self.subTest(expression=expression):
                result = evaluate(expression)
                self.assertEqual(result, expected)
                self.assertIs(type(result), int)

    def test_numbar_arithmetic_stays_numbar(self):
        for expression, expected in (
            ("SUM OF 2 AN 3.5", 5.5),
            ("DIFF OF 4.5 AN 2", 2.5),
            ("PRODUKT OF 2.0 AN 3", 6.0),
            ("QUOSHUNT OF 5 AN 2.0", 2.5),
            ("MOD OF 7 AN 2.5", 2.0),
            ("BIGGR OF 2.0 AN 2", 2.0),
            ("SMALLR OF 3 AN 2.0", 2.0),
        ):
            with self.subTest(expression=expression):
                result = evaluate(expression)
                self.assertEqual(result, expected)
                self.assertIs(type(result), float)

    def test_arithmetic_implicit_yarn_cast(self):
        self.assertEqual(evaluate('SUM OF "2" AN "7"'), 9)
        self.assertEqual(evaluate('MOD OF 7 AN "3.0"'), 1.0)

    def test_arithmetic_implicit_troof_cast(self):
        self.assertEqual(evaluate("SUM OF WIN AN 2"), 3)
        self.assertEqual(evaluate("PRODUKT OF FAIL AN 8"), 0)

    def test_arithmetic_invalid_yarn(self):
        with self.assertRaises(LolRuntimeError):
            evaluate('SUM OF "abc" AN 1')

    def test_integer_division_truncates_toward_zero(self):
        self.assertEqual(evaluate("QUOSHUNT OF -7 AN 2"), -3)
        self.assertEqual(evaluate("QUOSHUNT OF 7 AN -2"), -3)

    def test_arithmetic_nesting(self):
        self.assertEqual(evaluate("SUM OF PRODUKT OF 2 AN 3 AN 4"), 10)

    def test_division_by_zero(self):
        with self.assertRaises(LolRuntimeError):
            evaluate("QUOSHUNT OF 4 AN 0")

    def test_modulo_by_zero(self):
        with self.assertRaises(LolRuntimeError):
            evaluate("MOD OF 4 AN 0")

    def test_binary_boolean_operators(self):
        self.assertIs(evaluate("BOTH OF WIN AN FAIL"), False)
        self.assertIs(evaluate("EITHER OF WIN AN FAIL"), True)
        self.assertIs(evaluate("WON OF WIN AN WIN"), False)
        self.assertIs(evaluate("WON OF WIN AN FAIL"), True)

    def test_unary_not(self):
        self.assertIs(evaluate("NOT 0"), True)
        self.assertIs(evaluate('NOT "hi"'), False)

    def test_multi_boolean_operators(self):
        self.assertIs(evaluate("ALL OF WIN AN 1 AN WIN MKAY"), True)
        self.assertIs(evaluate("ANY OF FAIL AN 0 AN WIN MKAY"), True)
        self.assertIs(evaluate("ALL OF WIN AN FAIL MKAY"), False)

    def test_nested_boolean(self):
        self.assertIs(evaluate("BOTH OF WIN AN EITHER OF FAIL AN WIN"), True)

    def test_comparison_with_no_implicit_cast(self):
        self.assertIs(evaluate("BOTH SAEM WIN AN 1"), False)
        self.assertIs(evaluate("DIFFRINT FAIL AN 0"), True)
        self.assertIs(evaluate('BOTH SAEM "2" AN 2'), False)
        self.assertIs(evaluate("BOTH SAEM 1 AN 1.0"), True)

    def test_relational_comparison(self):
        self.assertIs(evaluate("BOTH SAEM 5 AN BIGGR OF 5 AN 3"), True)
        self.assertIs(evaluate("DIFFRINT 5 AN SMALLR OF 5 AN 3"), True)

    def test_smoosh(self):
        self.assertEqual(evaluate('SMOOSH "Hi " AN 3 AN WIN'), "Hi 3WIN")

    def test_smoosh_numbar_truncation(self):
        self.assertEqual(evaluate('SMOOSH 3.149 AN "!"'), "3.14!")

    def test_smoosh_noob_fails(self):
        interpreter, _ = make_interpreter()
        interpreter.environment.declare("x")
        expression = Parser(tokenize('SMOOSH "hi" AN x')).parse_expression()
        with self.assertRaises(LolRuntimeError):
            interpreter.evaluate(expression)

    def test_maek_to_troof(self):
        self.assertIs(evaluate('MAEK "" A TROOF'), False)

    def test_maek_to_yarn(self):
        self.assertEqual(evaluate("MAEK 3.149 A YARN"), "3.14")

    def test_maek_to_numbr(self):
        self.assertEqual(evaluate('MAEK "3.9" A NUMBR'), 3)

    def test_maek_to_numbar(self):
        self.assertEqual(evaluate('MAEK "3" A NUMBAR'), 3.0)

    def test_maek_invalid_cast(self):
        with self.assertRaises(LolRuntimeError):
            evaluate('MAEK "cat" A NUMBR')

    def test_maek_does_not_change_variable(self):
        interpreter, _ = run_program('MAEK x A YARN\n', 'I HAS A x ITZ 3\n')
        self.assertEqual(interpreter.environment.lookup("x"), 3)
        self.assertEqual(interpreter.environment.it, "3")

    def test_visible_plus_concatenation(self):
        _, output = run_program('VISIBLE "n=" + 2 + WIN\n')
        self.assertEqual(output, ["n=2WIN"])

    def test_visible_numbar_truncation(self):
        _, output = run_program('VISIBLE 3.149\n')
        self.assertEqual(output, ["3.14"])

    def test_is_now_a_recasts_variable(self):
        interpreter, output = run_program('x IS NOW A NUMBAR\nVISIBLE x\n',
                                          'I HAS A x ITZ 17\n')
        self.assertEqual(interpreter.environment.lookup("x"), 17.0)
        self.assertEqual(output, ["17.0"])

    def test_is_now_a_converts_noob_explicitly(self):
        interpreter, _ = run_program('x IS NOW A NUMBR\n', 'I HAS A x\n')
        self.assertEqual(interpreter.environment.lookup("x"), 0)

    def test_is_now_a_invalid_cast(self):
        with self.assertRaises(LolRuntimeError):
            run_program('x IS NOW A NUMBR\n', 'I HAS A x ITZ "oops"\n')

    def test_gimmeh_input_is_yarn(self):
        interpreter, _ = run_program('GIMMEH x\n', 'I HAS A x\n', input_text="12")
        self.assertEqual(interpreter.environment.lookup("x"), "12")


if __name__ == "__main__":
    unittest.main()