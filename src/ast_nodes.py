"""AST node definitions for the LOLCode parser.

Every node inherits `line_num` from `Node`, so the interpreter can report
runtime errors with the source line.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

from src.values import DataType
from src.tokens import TokenType

# Hierarchy

@dataclass
class Node:
    """Base class for every AST node."""
    line_num: int

@dataclass
class Expression(Node):
    """Base class for AST nodes that represent expressions."""

@dataclass
class Statement(Node):
    """Base class for AST nodes representing executable instructions."""

@dataclass
class Branch(Node):
    """Base class for branches within control-flow statements."""

# Main Node

@dataclass
class Program(Node):
    """Root node representing an entire LOLCODE program.

    Attributes:
        declarations: VariableDeclaration nodes from the WAZZUP section.
        statements: Executable statement nodes in the program body.
    """
    declarations: list[VariableDeclaration]
    statements: list[Statement]

# Simple Statements

@dataclass
class VariableDeclaration(Statement):
    """Declare a variable, optionally with an initial value.

    Attributes:
        name: Name of the declared variable.
        initial_value: Expression used to initialize the variable.
            None means the variable starts as NOOB.
    """
    name: str
    initial_value: Optional[Expression] = None


@dataclass
class Visible(Statement):
    """Display the evaluated values of one or more expressions.

    Attributes:
        operands: Expressions whose evaluated values are displayed,
            concatenated in order.
    """
    operands: list[Expression]


@dataclass
class Gimmeh(Statement):
    """Read user input and store it in an existing variable.

    Attributes:
        variable: Name of the variable receiving the input.
    """
    variable: str


@dataclass
class Assignment(Statement):
    """Assign the evaluated result of an expression to a variable.

    Attributes:
        variable: Name of the variable being updated.
        expression: Expression whose result is assigned.
    """
    variable: str
    expression: Expression


@dataclass
class TypecastAssignment(Statement):
    """Change the data type of an existing variable.

    Attributes:
        variable: Name of the variable being typecast.
        target_type: Data type to convert the variable into.
    """
    variable: str
    target_type: DataType


# Control flow

@dataclass
class MebbeBranch(Branch):
    """Represent a MEBBE branch in an O RLY? conditional.

    Attributes:
        condition: Expression evaluated to determine whether this branch runs.
        statements: Statements executed when the condition is satisfied.
    """
    condition: Expression
    statements: list[Statement]


@dataclass
class If(Statement):
    """Represent an O RLY? conditional statement.

    Attributes:
        ya_rly: Statements executed when IT is WIN.
        mebbe: Ordered MebbeBranch nodes for additional conditions.
        no_wai: Statements executed when no earlier branch is selected.
    """
    ya_rly: list[Statement]
    mebbe: list[MebbeBranch]
    no_wai: list[Statement]


@dataclass
class Case(Branch):
    """Represent an OMG case in a WTF? switch statement.

    Attributes:
        value: Expression compared against the current value of IT.
        statements: Statements executed when this case matches.
    """
    value: Expression
    statements: list[Statement]


@dataclass
class Switch(Statement):
    """Represent a WTF? switch statement.

    Attributes:
        cases: Ordered Case nodes evaluated by the switch statement.
        default: Statements executed when no case matches, or None
            when no OMGWTF default branch exists.
    """
    cases: list[Case]
    default: Optional[list[Statement]] = None


@dataclass
class Loop(Statement):
    """Represent an IM IN YR loop.

    Attributes:
        name: Identifier used to match IM IN YR with IM OUTTA YR.
        operation: Counter operation, either TokenType.UPPIN or TokenType.NERFIN.
        variable: Name of the variable used as the loop counter.
        condition_type: TIL, WILE, or None if no condition is specified.
        condition: Expression evaluated to determine when the loop stops,
            or None if no condition is specified.
        statements: Statements executed inside the loop body.
    """
    name: str
    operation: TokenType
    variable: str
    condition_type: Optional[TokenType]
    condition: Optional[Expression]
    statements: list[Statement]


@dataclass
class Break(Statement):
    """Represent GTFO, which exits the nearest enclosing loop or switch."""


@dataclass
class Return(Statement):
    """Represent FOUND YR, which returns a value from a function.

    Attributes:
        expression: Expression whose evaluated value is returned.
    """
    expression: Expression


@dataclass
class FunctionDefinition(Statement):
    """Represent a HOW IZ I function definition.

    Attributes:
        name: Name of the function.
        parameters: Names of the function's formal parameters.
        statements: Statements executed when the function is called.
    """
    name: str
    parameters: list[str]
    statements: list[Statement]


# Expressions

@dataclass
class Operand(Expression):
    """Represent a variable reference or literal value.

    Attributes:
        kind: Token category identifying the operand, such as
            TokenType.VARIABLE_IDENTIFIER or TokenType.NUMBR_LITERAL.
        value: Original lexeme representing the variable name or literal.
    """
    kind: TokenType
    value: str


@dataclass
class Operation(Expression):
    """Represent an arithmetic, boolean, or comparison operation.

    Attributes:
        operator_type: Token category identifying the operation,
            such as TokenType.SUM_OF or TokenType.BOTH_OF.
        operator: Original operator lexeme.
        operands: Expressions used as operands of the operation,
            in their original order.
    """
    operator_type: TokenType
    operator: str
    operands: list[Expression]


@dataclass
class Concatenation(Expression):
    """Represent an expression that joins multiple values into one YARN.

    Attributes:
        operands: Expressions whose evaluated values are concatenated
            in their original order.
    """
    operands: list[Expression]


@dataclass
class Maek(Expression):
    """Represent a MAEK expression that converts a value to another data type.

    Attributes:
        operator: Token identifying the MAEK keyword.
        operand: Expression whose value will be converted.
        target_type: Data type to which the value will be converted.
    """
    operator: TokenType
    operand: Expression
    target_type: DataType


@dataclass
class FunctionCall(Expression):
    """Represent an I IZ function call.

    Attributes:
        operator: Token identifying the function-call keyword.
        name: Name of the function being called.
        arguments: Expressions passed to the function, in parameter order.
    """
    operator: TokenType
    name: str
    arguments: list[Expression]