"""Unit tests for semantic analysis."""

import unittest

from src.lexer import tokenize
from src.parser import Parser
from src.semantic_analyzer import SemanticAnalyzer
from src.errors import SemanticError


def analyze_program(source):
    """Parse and semantically analyze a LOLCODE program."""
    parser = Parser(tokenize(source))
    program = parser.parse_program()

    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)

    return analyzer

class TestDeclarationSemanticAnalysis(unittest.TestCase):
    def test_variable_cannot_reference_itself_during_initialization(self):
        source = """
        HAI
        WAZZUP
        I HAS A x ITZ x
        BUHBYE
        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

class TestAssigmentSemanticAnalysis(unittest.TestCase):
    def test_assignment_to_undeclared_variable(self):
        source = """
        HAI
        WAZZUP
        I HAS A x ITZ 10
        BUHBYE

        y R x

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_assignment_with_undeclared_variable_in_expression(self):
        source = """
        HAI
        WAZZUP
        I HAS A x ITZ 10
        BUHBYE

        x R missing

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

class TestGimmehSemanticAnalysis(unittest.TestCase):
    def test_gimmeh_undeclared_variable(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        GIMMEH missing

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

class TestTypecastSemanticAnalysis(unittest.TestCase):
    def test_typecast_assignment_to_undeclared_variable(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        missing IS NOW A NUMBR

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

class TestConditionalSemanticAnalysis(unittest.TestCase):
    def test_undeclared_variable_in_mebbe_condition(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        O RLY?
            YA RLY
                VISIBLE "yes"
            MEBBE missing
                VISIBLE "maybe"
            NO WAI
                VISIBLE "no"
        OIC

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_before_if_statement(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        missing
        O RLY?
            YA RLY
                VISIBLE "yes"
            NO WAI
                VISIBLE "no"
        OIC

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)
   
class TestSwitchSemanticAnalysis(unittest.TestCase):
    def test_undeclared_variable_in_default_branch(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 1
        BUHBYE
        WTF?
        OMG 1
        GTFO
        OMGWTF
        VISIBLE missing
        OIC
        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_declared_variable_in_default_branch(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 1
        BUHBYE
        WTF?
        OMG 1
        GTFO
        OMGWTF
        VISIBLE x
        OIC
        KTHXBYE"""

        analyze_program(source)

    def test_undeclared_variable_in_switch_case_value(self):
        source = """HAI
        WAZZUP
        BUHBYE

        WTF?
        OMG missing
            VISIBLE "match"
            GTFO
        OIC

        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_in_switch_case_body(self):
        source = """HAI
        WAZZUP
        BUHBYE

        WTF?
        OMG 1
            VISIBLE missing
            GTFO
        OIC

        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)

class TestLoopSemanticAnalysis(unittest.TestCase):
    def test_undeclared_variable_in_loop_condition(self):
        source = """HAI
        WAZZUP
        BUHBYE
        IM IN YR test UPPIN YR x TIL missing
        GTFO
        IM OUTTA YR test
        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_in_loop_body(self):
        source = """HAI
        WAZZUP
        BUHBYE
        IM IN YR test UPPIN YR x TIL BOTH SAEM x AN 5
        VISIBLE missing
        GTFO
        IM OUTTA YR test
        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)


    def test_declared_variable_in_loop_condition(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 0
        BUHBYE

        IM IN YR test UPPIN YR x TIL BOTH SAEM x AN 5
        IM OUTTA YR test

        KTHXBYE"""

        analyze_program(source)

    def test_declared_variable_in_loop_body(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 0
        BUHBYE

        IM IN YR test UPPIN YR x TIL BOTH SAEM x AN 5
            VISIBLE x
        IM OUTTA YR test

        KTHXBYE"""

        analyze_program(source)
            
            
class TestFunctionSemanticAnalysis(unittest.TestCase):

    def test_function_can_access_parameter(self):
        source = """HAI
        WAZZUP
        BUHBYE

        HOW IZ I foo YR y
            VISIBLE y
        IF U SAY SO

        KTHXBYE"""

        analyzer = analyze_program(source)

        self.assertEqual(analyzer.variables, set())

    def test_function_cannot_access_global_variable(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 10
        BUHBYE

        HOW IZ I foo YR y
            VISIBLE x
        IF U SAY SO

        KTHXBYE"""

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_global_scope_restored_after_function(self):
        source = """HAI
        WAZZUP
        I HAS A x ITZ 10
        BUHBYE

        HOW IZ I foo YR y
            VISIBLE y
        IF U SAY SO

        VISIBLE x
        KTHXBYE"""

        analyzer = analyze_program(source)

        self.assertEqual(analyzer.variables, {"x"})

    def test_duplicate_function_definition(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I foo
        IF U SAY SO

        HOW IZ I foo
        IF U SAY SO

        KTHXBYE
        """

        # Assert that analyzing this program raises SemanticError
        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undefined_function_call(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        VISIBLE I IZ missing MKAY

        KTHXBYE
        """

        # Assert that analyzing this program raises SemanticError
        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_call_with_too_few_arguments(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        VISIBLE I IZ add YR 5 MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_call_with_too_many_arguments(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        VISIBLE I IZ add YR 5 AN YR 10 AN YR 15 MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_call_with_correct_argument_count(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        VISIBLE I IZ add YR 5 AN YR 5 MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_function_called_before_definition(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        VISIBLE I IZ add YR 5 AN YR 5 MKAY

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_duplicate_function_parameters(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x AN YR x
            FOUND YR SUM OF x AN x
        IF U SAY SO

        VISIBLE I IZ add YR 5 AN YR 3 MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_in_function_return(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I calculate
            FOUND YR missing_variable
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undefined_function_in_return_expression(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I calculate
            FOUND YR I IZ missing_function MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_in_declaration_initializer(self):
        source = """
        HAI
        WAZZUP
        I HAS A result ITZ missing_variable
        BUHBYE        
        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undefined_function_in_declaration_initializer(self):
        source = """
        HAI
        WAZZUP
        I HAS A result ITZ I IZ missing_function MKAY
        BUHBYE

        KTHXBYE        
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undefined_function_in_nested_function_argument(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x
            FOUND YR x
        IF U SAY SO

        HOW IZ I calculate
            FOUND YR I IZ add YR I IZ missing_function MKAY MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_duplicate_variable_declarations(self):
        source = """
        HAI
        WAZZUP
        I HAS A x ITZ 10
        I HAS A x ITZ 20
        BUHBYE

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_argument(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I age YR x
            FOUND YR SUM OF x AN 1
        IF U SAY SO

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        I IZ age YR I IZ add YR 2 AN YR 5 MKAY MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_call(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I add YR x AN YR y
            FOUND YR SUM OF x AN y
        IF U SAY SO

        HOW IZ I age YR x AN YR y
            FOUND YR SUM OF I IZ add YR x AN YR y MKAY AN 1
        IF U SAY SO

        VISIBLE I IZ age YR 2 AN YR 5 MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_function_inside_a_function_call(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I age YR x AN YR y
            HOW IZ I add YR x AN YR y
                    FOUND YR SUM OF x AN y
                IF U SAY SO
            FOUND YR SUM OF I IZ add YR x AN YR y MKAY AN 1
        IF U SAY SO

        VISIBLE I IZ age YR 2 AN YR 5 MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_function_cannot_access_another_functions_parameter(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I first YR a
            VISIBLE a
        IF U SAY SO

        HOW IZ I second
            VISIBLE a
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_undeclared_variable_in_function_argument(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I double YR x
            FOUND YR SUM OF x AN x
        IF U SAY SO

        VISIBLE I IZ double YR missing MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_call_with_unexpected_arguments(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I double YR x
            FOUND YR SUM OF x AN x
        IF U SAY SO

        VISIBLE I IZ double YR missing MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_without_arguments(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I greet
            FOUND YR "Hello"
        IF U SAY SO

        VISIBLE I IZ greet MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_recursive_function_calls(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I countdown YR n
            FOUND YR I IZ countdown YR n MKAY
        IF U SAY SO

        KTHXBYE
        """

        analyze_program(source)

    def test_undeclared_variable_in_recursive_function_call(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I countdown YR n
            FOUND YR I IZ countdown YR missing MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_parameter_in_nested_expression(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I double YR x
            FOUND YR SUM OF x AN x
        IF U SAY SO

        KTHXBYE
        """

        analyze_program(source)

    def test_variable_names_are_case_sensitive(self):
        source = """
        HAI
        WAZZUP
        I HAS A age
        I HAS A Age
        BUHBYE

        age R 20
        Age R 25

        KTHXBYE
        """

        analyze_program(source)

    def test_variable_reference_with_different_case(self):
        source = """
        HAI
        WAZZUP
        I HAS A age
        BUHBYE

        VISIBLE Age

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_function_names_are_case_sensitive(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I greet
            FOUND YR "Hello"
        IF U SAY SO

        HOW IZ I Greet
            FOUND YR "Hi"
        IF U SAY SO

        VISIBLE I IZ greet MKAY
        VISIBLE I IZ Greet MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_function_call_with_different_case(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I greet
            FOUND YR "Hello"
        IF U SAY SO

        VISIBLE I IZ Greet MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_accessible_inside_parent(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner YR x
                FOUND YR SUM OF x AN 1
            IF U SAY SO

            FOUND YR I IZ inner YR 5 MKAY
        IF U SAY SO

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_inaccessible_outside_parent(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner YR x
                FOUND YR SUM OF x AN 1
            IF U SAY SO

            FOUND YR I IZ inner YR 5 MKAY
        IF U SAY SO

        VISIBLE I IZ inner YR 5 MKAY

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_accessible_inside_parent(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR 1
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        VISIBLE I IZ outer MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_can_call_parent(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR I IZ outer MKAY
            IF U SAY SO

            FOUND YR 1
        IF U SAY SO

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_cannot_access_parent_parameter(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer YR x
            HOW IZ I inner
                FOUND YR x
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_cannot_access_parent_local_variable(self):
        source = """
        HAI
        WAZZUP
        I HAS A x ITZ 10
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR x
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_removed_after_parent_scope_ends(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR 1
            IF U SAY SO

            FOUND YR 0
        IF U SAY SO

        HOW IZ I another
            FOUND YR I IZ inner MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)   

    def test_function_can_contain_nested_function(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I middle
                HOW IZ I inner
                    FOUND YR 1
                IF U SAY SO

                FOUND YR I IZ inner MKAY
            IF U SAY SO

            FOUND YR I IZ middle MKAY
        IF U SAY SO

        VISIBLE I IZ outer MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_functions_can_call_sibling_functions(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I first
                FOUND YR 1
            IF U SAY SO

            HOW IZ I second
                FOUND YR I IZ first MKAY
            IF U SAY SO

            FOUND YR I IZ second MKAY
        IF U SAY SO

        VISIBLE I IZ outer MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_can_call_itself(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR I IZ inner MKAY
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        KTHXBYE
        """

        analyze_program(source)

    def test_nested_function_cannot_call_later_sibling(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I first
                FOUND YR I IZ second MKAY
            IF U SAY SO

            HOW IZ I second
                FOUND YR 1
            IF U SAY SO

            FOUND YR I IZ first MKAY
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_nested_function_can_receive_parent_parameter(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer YR x
            HOW IZ I inner YR y
                FOUND YR y
            IF U SAY SO

            FOUND YR I IZ inner YR x MKAY
        IF U SAY SO

        VISIBLE I IZ outer YR 10 MKAY

        KTHXBYE
        """

        analyze_program(source)

    def test_duplicate_nested_function_names(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I outer
            HOW IZ I inner
                FOUND YR 1
            IF U SAY SO

            HOW IZ I inner
                FOUND YR 2
            IF U SAY SO

            FOUND YR 0
        IF U SAY SO

        KTHXBYE
        """

        with self.assertRaises(SemanticError):
            analyze_program(source)

    def test_same_nested_function_name_in_separate_scopes(self):
        source = """
        HAI
        WAZZUP
        BUHBYE

        HOW IZ I first_outer
            HOW IZ I inner
                FOUND YR 1
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        HOW IZ I second_outer
            HOW IZ I inner
                FOUND YR 2
            IF U SAY SO

            FOUND YR I IZ inner MKAY
        IF U SAY SO

        VISIBLE I IZ first_outer MKAY
        VISIBLE I IZ second_outer MKAY

        KTHXBYE
        """

        analyze_program(source)
        
if __name__ == "__main__":
    unittest.main()