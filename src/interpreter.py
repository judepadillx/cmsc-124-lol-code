<<<<<<< HEAD
from src.errors import DuplicateVariableError, UndeclaredVariableError, SemanticError
=======
from src.errors import DuplicateVariableError, UndeclaredVariableError, SemanticError, LolRuntimeError
>>>>>>> 58096dd8c1cd8360a37fcf58973d877aff432f81
from src.ast_nodes import Node, Visible, Assignment, Gimmeh, Expression


class Environment:
    """Manage variable declarations, values, and lookups during execution."""

    def __init__(self):
        """Initialize an empty environment and the implicit IT variable."""
        self.variables = {}
        self.it = None

    def declare(self, variable_name, value=None):
        """Declare a new variable in the environment.

        Args:
            variable_name (str): Name of the variable to declare.
            value: Initial value of the variable. Defaults to None (NOOB).

        Raises:
            DuplicateVariableError: If the variable has already been declared.
        """
        if variable_name in self.variables:
            raise DuplicateVariableError(variable_name)

        self.variables[variable_name] = value

    def _check_declared(self, variable_name):
        """Check whether a variable has been declared.

        Args:
            variable_name (str): Name of the variable to check.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        if variable_name not in self.variables:
            raise UndeclaredVariableError(variable_name)

    def lookup(self, variable_name):
        """Retrieve the current value of a declared variable.

        Args:
            variable_name (str): Name of the variable to retrieve.

        Returns:
            The current value of the variable, or None if uninitialized.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        return self.variables[variable_name]

    def assign(self, variable_name, value):
        """Update the value of an existing variable.

        Args:
            variable_name (str): Name of the variable to update.
            value: New value to assign to the variable.

        Raises:
            UndeclaredVariableError: If the variable has not been declared.
        """
        self._check_declared(variable_name)
        self.variables[variable_name] = value


class Interpreter:
    """Execute LOLCODE programs by processing their AST nodes."""

    def __init__(self, write, read):
        """Initialize the interpreter and its execution dependencies.

        Args:
            write: Callback for displaying program output.
            read: Callback for receiving user input.
        """
        self.write = write
        self.read = read
        self.environment = Environment()
        self.dispatch_table = {
            Visible: self.execute_visible,
            Assignment: self.execute_assignment,
            Gimmeh: self.execute_gimmeh,
        }

    def execute(self, program):
        """Execute a program's declarations and statements.

        Processes variable declarations first, then executes statements
        in their original order.

        Args:
            program (Program): The parsed LOLCODE program to execute.
        """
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

    def evaluate(self, expression):
        """Evaluate an expression and return its resulting value.

        Args:
            expression: AST node representing the expression to evaluate.

        Returns:
            The evaluated Python value.

        Raises:
            LolRunTimeError and DuplicateVariableError
        """
        pass

    def execute_visible(self, node):
        """Evaluate and display the operands of a VISIBLE statement.

        Args:
            node (Visible): AST node containing the output operands.
        """
        output_parts = []

        for operand in node.operands:
            try:
                value = self.evaluate(operand)
                output_parts.append(str(value))
            except UndeclaredVariableError as e:
                raise SemanticError(node.line_num, e.message) from e
            except LolRuntimeError as e:
                raise LolRuntimeError(operand.line_num, e.message) from e
            
        output = "".join(output_parts)
        self.write(output)

    def execute_assignment(self, node):
        """Evaluate an expression and assign its value to a variable.

        Args:
            node (Assignment): AST node containing the target variable
                and the expression to evaluate.
        """
        try:
            value = self.evaluate(node.expression)
            self.environment.assign(node.variable, value)
        except UndeclaredVariableError as e:
            raise SemanticError(node.line_num, e.message) from e
<<<<<<< HEAD
=======
        except LolRuntimeError as e:
            raise LolRuntimeError(node.expression.line_num, e.message) from e
>>>>>>> 58096dd8c1cd8360a37fcf58973d877aff432f81

    def execute_gimmeh(self, node):
        """Receive user input and store it in an existing variable.

        Args:
            node (Gimmeh): AST node identifying the target variable.
        """
        try:
            value = self.read()
            self.environment.assign(node.variable, value)
        except UndeclaredVariableError as e:
            raise SemanticError(node.line_num, e.message) from e
<<<<<<< HEAD
        
=======

>>>>>>> 58096dd8c1cd8360a37fcf58973d877aff432f81
    def execute_statement(self, node):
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
        