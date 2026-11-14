from collections.abc import Callable

from src.errors import (
    DuplicateVariableError, 
    UndeclaredVariableError, 
    SemanticError, 
    LolRuntimeError
)
from src.ast_nodes import (
    Visible, 
    Assignment, 
    Gimmeh, 
    Expression,
    Program,
    Statement
)
from src.semantic_analyzer import SemanticAnalyzer

Value = int | float | str | bool | None

class Environment:
    """Manage variable declarations, values, and lookups during execution."""

    def __init__(self) -> None:
        """Initialize an empty environment and the implicit IT variable."""
        self.variables: dict[str, Value] = {}
        self.it: Value = None

    def declare(self, variable_name: str, value: Value = None) -> None:
        """Declare a new variable in the environment.

        Args:
            variable_name: Name of the variable to declare.
            value: Initial value of the variable. Defaults to None (NOOB).

        Raises:
            DuplicateVariableError: If the variable has already been declared.
        """
        if variable_name in self.variables:
            raise DuplicateVariableError(variable_name)

        self.variables[variable_name] = value

    def _check_declared(self, variable_name: str) -> None:
        """Check whether a variable has been declared.

        Args:
            variable_name: Name of the variable to check.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        if variable_name not in self.variables:
            raise UndeclaredVariableError(variable_name)

    def lookup(self, variable_name: str) -> Value:
        """Retrieve the current value of a declared variable.

        Args:
            variable_name: Name of the variable to retrieve.

        Returns:
            The current value of the variable, or None if uninitialized.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        return self.variables[variable_name]

    def assign(self, variable_name: str, value: Value) -> None:
        """Update the value of an existing variable.

        Args:
            variable_name: Name of the variable to update.
            value: New value to assign to the variable.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        self.variables[variable_name] = value


class Interpreter:
    """Execute LOLCODE programs by processing their AST nodes."""

    def __init__(self, write: Callable[[str], None], read: Callable[[], str]) -> None:
        """Initialize the interpreter and its execution dependencies.

        Args:
            write: Callback for displaying program output.
            read: Callback for receiving user input.
        """
        self.write = write
        self.read = read
        self.environment = Environment()
        self.dispatch_table: dict[type[Statement], Callable[[Statement], None]] = {
            Visible: self.execute_visible,
            Assignment: self.execute_assignment,
            Gimmeh: self.execute_gimmeh,
        }

    def execute(self, program: Program) -> None:
        """Execute a program's declarations and statements.

        Processes variable declarations first, then executes statements
        in their original order.

        Args:
            program: The parsed LOLCODE program to execute.

        Raises:
            SemanticError: If the program fails semantic analysis.
            LolRuntimeError: If execution fails at runtime.
        """
        SemanticAnalyzer().analyze(program)

        for declaration in program.declarations:
            initial_value = declaration.initial_value
            value = None
            
            if isinstance(initial_value, Expression):
                try:
                    value = self.evaluate(initial_value)
                except UndeclaredVariableError as e:
                    raise SemanticError(declaration.line_num, e.message) from e
                except LolRuntimeError as e:
                    raise LolRuntimeError(initial_value.line_num, e.message) from e

            try:
                self.environment.declare(declaration.name, value)
            except DuplicateVariableError as e:
                raise SemanticError(declaration.line_num, e.message) from e
        for statement in program.statements:
            self.execute_statement(statement)

    def evaluate(self, expression: Expression) -> Value:
        """Evaluate an expression and return its resulting value.

        Args:
            expression: AST node representing the expression to evaluate.

        Returns:
            The evaluated Python value.

        Raises:
            UndeclaredVariableError: If an operand names an undeclared variable.
            LolRuntimeError: If evaluation fails at runtime.
        """
        pass

    def execute_statement(self, node: Statement | Expression) -> None:
        """Dispatch a statement to its corresponding execution handler.

        Args:
            node: AST node representing the statement to execute.

        Raises:
            NotImplementedError: If the node type has no registered handler.
        """
        handler = self.dispatch_table.get(type(node))

        if handler is not None:
            handler(node)
        elif isinstance(node, Expression):
            try:
                value = self.evaluate(node)        
                self.environment.it = value
            except LolRuntimeError as e:
                raise LolRuntimeError(node.line_num, e.message) from e
        else:
            raise NotImplementedError(
                f"'{type(node).__name__}' is not yet implemented."
            )

    def execute_visible(self, visible: Visible) -> None:
        """Evaluate and display the operands of a VISIBLE statement.

        Args:
            visible: AST node containing the output operands.
        """
        output_parts = []

        for operand in visible.operands:
            try:
                value = self.evaluate(operand)
                output_parts.append(str(value))
            except UndeclaredVariableError as e:
                raise SemanticError(visible.line_num, e.message) from e
            except LolRuntimeError as e:
                raise LolRuntimeError(operand.line_num, e.message) from e
            
        output = "".join(output_parts)
        self.write(output)

    def execute_assignment(self, assignment: Assignment) -> None:
        """Evaluate an expression and assign its value to a variable.

        Args:
            assignment: AST node containing the target variable
                and the expression to evaluate.
        """
        try:
            value = self.evaluate(assignment.expression)
            self.environment.assign(assignment.variable, value)
        except UndeclaredVariableError as e:
            raise SemanticError(assignment.line_num, e.message) from e
        except LolRuntimeError as e:
            raise LolRuntimeError(assignment.expression.line_num, e.message) from e

    def execute_gimmeh(self, gimmeh: Gimmeh) -> None:
        """Receive user input and store it in an existing variable.

        Args:
            gimmeh: AST node identifying the target variable.
        """
        try:
            value = self.read()
            self.environment.assign(gimmeh.variable, value)
        except UndeclaredVariableError as e:
            raise SemanticError(gimmeh.line_num, e.message) from e
        