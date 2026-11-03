"""AST node definitions for the LOLCode parser.

Every node inherits `line_num` from `Node`, so the interpreter can report
runtime errors with the source line.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Node:
    """Base class for every AST node."""
    line_num: int

@dataclass
class Program(Node):
    declarations: list
    statements: list


@dataclass
class VariableDeclaration(Node):
    name: str
    initial_value: Optional[Node] = None


# Simple statements

@dataclass
class Visible(Node):
    operands: list


@dataclass
class Gimmeh(Node):
    variable: str


@dataclass
class Assignment(Node):
    variable: str
    expression: Node


@dataclass
class TypecastAssignment(Node):
    variable: str
    target_type: str


# Control flow

@dataclass
class MebbeBranch(Node):
    condition: Node
    statements: list


@dataclass
class If(Node):
    ya_rly: list
    mebbe: list
    no_wai: list


@dataclass
class Case(Node):
    value: Node
    statements: list


@dataclass
class Switch(Node):
    cases: list
    default: Optional[list] = None


@dataclass
class Loop(Node):
    name: str
    operation: str
    variable: str
    condition_type: str
    condition: Node
    statements: list


@dataclass
class Break(Node):
    pass


@dataclass
class Return(Node):
    expression: Node


@dataclass
class FunctionDefinition(Node):
    name: str
    parameters: list
    statements: list


# Expressions

@dataclass
class Operand(Node):
    """A variable or a literal. `kind` is the token type name,
    for example "VARIABLE_IDENTIFIER" or "NUMBR_LITERAL"."""
    kind: str
    value: str


@dataclass
class Operation(Node):
    """Arithmetic, boolean, comparison and SMOOSH operations.
    `operator_type` is the token type name, for example "SUM_OF"."""
    operator_type: str
    operator: str
    operands: list


@dataclass
class Concatenation(Node):
    """Operands joined with '+' (used by VISIBLE and other expressions)."""
    operands: list


@dataclass
class Maek(Node):
    operator: str
    operand: Node
    target_type: str


@dataclass
class FunctionCall(Node):
    operator: str
    name: str
    arguments: list