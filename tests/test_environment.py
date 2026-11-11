"""Unit test for Environment."""

import unittest

from src.interpreter import Environment
from src.errors import DuplicateVariableError, UndeclaredVariableError


class TestEnvironment(unittest.TestCase):
    def test_simple_declaration_is_accepted(self):
        environment = Environment()
        environment.declare("x")

        self.assertEqual(environment.lookup("x"), None)

    def test_simple_declaration_with_value_is_accepted(self):
        environment = Environment()
        environment.declare("x", 5)

        self.assertEqual(environment.lookup("x"), 5)

    def test_lookup_undeclared_variable_raises_error(self):
        environment = Environment()

        with self.assertRaises(UndeclaredVariableError):
            environment.lookup("x")

    def test_double_declaration_raises_error(self):
        environment = Environment()
        environment.declare("x", 5)

        with self.assertRaises(DuplicateVariableError):
            environment.declare("x", 5)

    def test_simple_assignment_is_accepted(self):
        environment = Environment()
        environment.declare("x", 5)
        environment.assign("x", 10)

        self.assertEqual(environment.lookup("x"), 10)

    def test_undeclared_assignment_raises_error(self):
        environment = Environment()

        with self.assertRaises(UndeclaredVariableError):
            environment.assign("x", 5)
