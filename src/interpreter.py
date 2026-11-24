from collections.abc import Callable
from decimal import Decimal, ROUND_DOWN
import math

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
    Statement,
    Operand,
    Operation,
    Concatenation,
    Maek,
    FunctionCall,
    FunctionDefinition,
    Return,
    If,
    Switch,
    Case,
    Break,
    Loop,
    TypecastAssignment
)
from src.semantic_analyzer import SemanticAnalyzer
from src.tokens import TokenType
from src.values import DataType, cast_to_number, cast_value, cast_to_yarn, cast_to_troof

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

    def get_variables(self) -> dict[str, Value]:
        """Return a copy of the current variables."""
        return self.variables.copy()

class ReturnSignal(Exception):
    """Custom exception to signal a return from a function."""
    def __init__(self, value: Value) -> None:
        """Initialize the return signal with the return value.

        Args:
            value: The value to return from the function.
        """
        self.value = value

class BreakSignal(Exception):
    """Custom exception to signal a GTFO statement."""
    pass

class FunctionExitSignal(Exception):
    """Signal that a function should terminate and return NOOB."""
    pass

class Interpreter:
    """Execute LOLCODE programs by processing their AST nodes."""

    def __init__(
        self, 
        write: Callable[[str], None], 
        read: Callable[[], str],
        on_update: Callable[[], None] | None = None
    ) -> None:
        """Initialize the interpreter and its execution dependencies.

        Args:
            write: Callback for displaying program output.
            read: Callback for receiving user input.
        """
        self.write = write
        self.read = read
        self.on_update = on_update
        self.environment = Environment()
        self.function_scopes = [{}]
        self.control_structure_depth = 0
        self.inside_function = False
        self.dispatch_table: dict[type[Statement], Callable[[Statement], None]] = {
            Visible: self.execute_visible,
            Assignment: self.execute_assignment,
            TypecastAssignment: self.execute_typecast_assignment,
            Gimmeh: self.execute_gimmeh,
            FunctionDefinition: self.execute_function_definition,
            Return: self.execute_return,
            If: self.execute_if,
            Switch: self.execute_switch,
            Break: self.execute_break,
            Loop: self.execute_loop
        }

    def _notify_update(self) -> None:
        """Notify the GUI that the variable values have changed."""
        if self.on_update is not None:
            self.on_update()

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

            self._notify_update()
        for statement in program.statements:
            self.execute_statement(statement)

    # def cast_to_troof(self, value: Value, line_num: int = 0) -> bool:
    #     """Convert a value to its LOLCODE TROOF equivalent.

    #     NOOB, numerical zero, and empty YARN become FAIL.
    #     All other values become WIN.
    #     """

    #     if value is None:
    #         return False
    #     elif isinstance(value, bool):
    #         return value
    #     elif isinstance(value, (int, float)):
    #         return value != 0
    #     elif isinstance(value, str):
    #         return value != ""

    #     raise LolRuntimeError(line_num, "Cannot convert value to TROOF.")

    
    # def cast_to_yarn(self, value: Value, line_num: int = 0, allow_noob: bool = False) -> str:
    #     """Convert a value to its LOLCODE YARN equivalent."""

    #     if value is None:
    #         if allow_noob:
    #             return ""
    #         raise LolRuntimeError(
    #             line_num,
    #             "Cannot implicitly convert NOOB to YARN."
    #         )

    #     elif isinstance(value, bool):
    #         return "WIN" if value else "FAIL"

    #     elif isinstance(value, float):
    #         # Keep NUMBAR output finite before formatting it.
    #         if not math.isfinite(value):
    #             raise LolRuntimeError(line_num, "Cannot convert value to YARN.")
    #         truncated_value = Decimal(str(value)).quantize(
    #             Decimal("0.01"),
    #             rounding=ROUND_DOWN
    #         )

    #         if truncated_value == 0:
    #             truncated_value = Decimal("0.00")

    #         text = format(truncated_value, "f").rstrip("0").rstrip(".")
    #         # NUMBAR values keep the .0 when the decimal part is zero
    #         if "." not in text:
    #             return text + ".0"
    #         return text

    #     else:
    #         return str(value)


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

        # Check if the expression is an operand (literal or variable).
        if isinstance(expression, Operand):
            if expression.kind == TokenType.VARIABLE_IDENTIFIER:    # Operand refers to existing var
                if expression.value == "IT":
                    return self.environment.it
                
                return self.environment.lookup(expression.value)
            
            elif expression.kind == TokenType.NUMBR_LITERAL:        # Operand is a whole number
                return int(expression.value)

            elif expression.kind == TokenType.NUMBAR_LITERAL:       # Operand is a decimal number
                return float(expression.value)

            elif expression.kind == TokenType.YARN_LITERAL:         # Operand is a string
                return expression.value[1:-1]                       # Remove the surrounding quotes

            elif expression.kind == TokenType.TROOF_LITERAL:        # Operand is a boolean
                return expression.value == "WIN"                    # Return True for WIN, False for FAIL

        # Check if the expression is an operation (arithmetic, boolean, or comparison).
        elif isinstance(expression, Operation):

            # Check if the operator is an arithmetic op
            if expression.operator_type in {
                TokenType.SUM_OF,
                TokenType.DIFF_OF,
                TokenType.PRODUKT_OF,
                TokenType.QUOSHUNT_OF,
                TokenType.MOD_OF,
                TokenType.BIGGR_OF,
                TokenType.SMALLR_OF
            }:

                # Evaluate first and second operands to get their values
                left = self.evaluate(expression.operands[0])
                right = self.evaluate(expression.operands[1])

                # Convert numeric YARNs and TROOFs before the numeric check.
                left = cast_to_number(left, expression.line_num)
                right = cast_to_number(right, expression.line_num)

                # Require numeric operands, excluding boolean values
                if (not isinstance(left, (int, float)) or isinstance(left, bool) or
                    not isinstance(right, (int, float)) or isinstance(right, bool)
                ):
                    raise LolRuntimeError(
                        expression.line_num,
                        "Arithmetic operations require numeric operands."
                    )

                # Perform arithmetic operation based on operator type
                if expression.operator_type == TokenType.SUM_OF:
                    return left + right
                elif expression.operator_type == TokenType.DIFF_OF:
                    return left - right
                elif expression.operator_type == TokenType.PRODUKT_OF:
                    return left * right
                elif expression.operator_type == TokenType.QUOSHUNT_OF:
                    if right == 0:
                        raise LolRuntimeError(
                            expression.line_num,
                            "Cannot divide by zero."
                        )
                    # Truncate NUMBR division results toward zero.
                    if isinstance(left, int) and isinstance(right, int):
                        answer = abs(left) // abs(right)
                        if (left < 0) != (right < 0):
                            answer = -answer
                        return answer
                    return left / right
                elif expression.operator_type == TokenType.MOD_OF:
                    if right == 0:
                        raise LolRuntimeError(
                            expression.line_num,
                            "Cannot perform modulo by zero."
                        )
                    return left % right
                elif expression.operator_type == TokenType.BIGGR_OF:
                    # A NUMBAR operand means the result is also NUMBAR.
                    if isinstance(left, float) or isinstance(right, float):
                        return float(max(left, right))
                    return max(left, right)
                elif expression.operator_type == TokenType.SMALLR_OF:
                    if isinstance(left, float) or isinstance(right, float):
                        return float(min(left, right))
                    return min(left, right)

            # Check if the operator is boolean
            elif expression.operator_type in {
                TokenType.BOTH_OF,
                TokenType.EITHER_OF,
                TokenType.WON_OF,
                TokenType.NOT,
                TokenType.ALL_OF,
                TokenType.ANY_OF
            }:

                # NOT is unary
                if expression.operator_type == TokenType.NOT:
                    value = self.evaluate(expression.operands[0])
                    return not cast_to_troof(value)

                # ALL OF checks whether all operands are True
                elif expression.operator_type == TokenType.ALL_OF:
                    values = [cast_to_troof(self.evaluate(operand))
                              for operand in expression.operands]
                    return all(values)

                # ANY OF checks whether at least one operand is True
                elif expression.operator_type == TokenType.ANY_OF:
                    values = [cast_to_troof(self.evaluate(operand))
                              for operand in expression.operands]
                    return any(values)

                # BOTH OF, EITHER OF, and WON OF are binary
                left = cast_to_troof(self.evaluate(expression.operands[0]))
                right = cast_to_troof(self.evaluate(expression.operands[1]))

                if expression.operator_type == TokenType.BOTH_OF:
                    return left and right
                elif expression.operator_type == TokenType.EITHER_OF:
                    return left or right
                elif expression.operator_type == TokenType.WON_OF:
                    return left != right

            # Check if the operator is a comparison
            elif expression.operator_type in {
                TokenType.BOTH_SAEM,
                TokenType.DIFFRINT
            }:
                left = self.evaluate(expression.operands[0])
                right = self.evaluate(expression.operands[1])

                # Compare values without implicit typecasting.
                if isinstance(left, bool) != isinstance(right, bool):
                    return expression.operator_type == TokenType.DIFFRINT

                if expression.operator_type == TokenType.BOTH_SAEM:
                    return left == right
                elif expression.operator_type == TokenType.DIFFRINT:
                    return left != right

            # Check if the operator is SMOOSH
            elif expression.operator_type == TokenType.SMOOSH:

                # Evaluate each operand and implicitly convert it to YARN
                values = [cast_to_yarn(self.evaluate(operand))
                          for operand in expression.operands]
                return "".join(values)

        # Check if the expression is a concatenation
        elif isinstance(expression, Concatenation):

            # Evaluate each operand and implicitly convert it to YARN
            values = [cast_to_yarn(self.evaluate(operand))
                      for operand in expression.operands]
            return "".join(values)

        # Check if the expression is a type conversion (MAEK)
        elif isinstance(expression, Maek):
            value = self.evaluate(expression.operand)

            # Convert the value to the specified target type
            if expression.target_type == DataType.TROOF:
                return cast_to_troof(value, expression.line_num)

            elif expression.target_type == DataType.YARN:
                return cast_to_yarn(
                        value,
                        expression.line_num,
                        allow_noob=True
                    )

            elif expression.target_type == DataType.NUMBR:

                # NOOB becomes zero
                if value is None:
                    return 0

                # WIN becomes 1 and FAIL becomes 0
                elif isinstance(value, bool):
                    return 1 if value else 0

                # NUMBAR becomes NUMBR by truncating its decimal portion
                elif isinstance(value, (int, float)):
                    return int(value)

                # YARN becomes NUMBR if it contains valid numeric characters
                elif isinstance(value, str):
                    try:
                        if not value or any(
                            character not in "0123456789-."
                            for character in value
                        ):
                            raise ValueError

                        return int(float(value))

                    except (ValueError, OverflowError):
                        raise LolRuntimeError(
                            expression.line_num,
                            "Cannot convert value to NUMBR."
                        )

            elif expression.target_type == DataType.NUMBAR:

                # NOOB becomes zero
                if value is None:
                    return 0.0

                # WIN becomes 1.0 and FAIL becomes 0.0
                elif isinstance(value, bool):
                    return 1.0 if value else 0.0

                # NUMBR and NUMBAR become floating-point values
                elif isinstance(value, (int, float)):
                    return float(value)

                # YARN becomes NUMBAR if it contains valid numeric characters
                elif isinstance(value, str):
                    try:
                        if not value or any(
                            character not in "0123456789-."
                            for character in value
                        ):
                            raise ValueError

                        return float(value)

                    except (ValueError, OverflowError):
                        raise LolRuntimeError(
                            expression.line_num,
                            "Cannot convert value to NUMBAR."
                        )

            elif expression.target_type == DataType.NOOB:
                return None

            raise LolRuntimeError(
                expression.line_num,
                "Unsupported type conversion."
            )

        # Check if the expression is a function call
        elif isinstance(expression, FunctionCall):
            return self.execute_function_call(expression)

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

    def execute_if(self, statement: If) -> None:
        """Execute an O RLY? conditional statement.

        Checks the value of IT and executes the appropriate branch.

        Args:
            statement: AST node containing the YA RLY, MEBBE, and NO WAI branches.
        """

        # Check whether IT evaluates to WIN
        if cast_to_troof(self.environment.it, statement.line_num):

            # Execute the statements inside YA RLY
            for nested_statement in statement.ya_rly:
                self.execute_statement(nested_statement)

            return

        # Check the MEBBE branches in their original order
        for branch in statement.mebbe:

            # Evaluate the MEBBE condition
            condition = self.evaluate(branch.condition)

            # Check whether the condition evaluates to WIN
            if cast_to_troof(condition, branch.condition.line_num):

                # Execute the statements inside the matching MEBBE.
                for nested_statement in branch.statements:
                    self.execute_statement(nested_statement)

                return

        # If no previous branch matched, execute NO WAI
        if statement.no_wai is not None:
            for nested_statement in statement.no_wai:
                self.execute_statement(nested_statement)

    def execute_switch(self, statement: Switch) -> None:
        """Execute a WTF? switch statement.

        Compares IT against the OMG case values and executes
        the matching case and subsequent cases until GTFO.
        """

        # Get current value of IT
        it_value = self.environment.it

        # Store the index of the first matching case
        matching_index = None

        # Search for a case whose value matches IT
        for index, case in enumerate(statement.cases):
            case_value = self.evaluate(case.value)

            if it_value == case_value:
                matching_index = index
                break

        # Track the switch as an active control structure
        self.control_structure_depth += 1

        try:
            # If a matching case exists, execute it and following cases
            if matching_index is not None:
                for case in statement.cases[matching_index:]:
                    for nested_statement in case.statements:
                        self.execute_statement(nested_statement)

            # If no case matches, execute OMGWTF if it exists
            elif statement.default is not None:
                for nested_statement in statement.default:
                    self.execute_statement(nested_statement)

        except BreakSignal:
            # GTFO exits the switch
            return

        finally:
            # Restore the control structure depth
            self.control_structure_depth -= 1

    def execute_break(self, statement: Break) -> None:
        """Execute GTFO by signaling the nearest loop or switch to exit."""

        if self.control_structure_depth > 0:
            raise BreakSignal()
        elif self.inside_function:
            raise FunctionExitSignal()
        else:
            raise BreakSignal()

    def execute_loop(self, statement: Loop) -> None:
        """Execute an IM IN YR loop statement.

        Repeats the loop body while its condition permits execution.
        Updates the loop variable after each iteration.
        """

        self.control_structure_depth += 1

        try:
            while True:

                # Evaluate the loop condition only if one is specified
                if statement.condition is not None:
                    condition = self.evaluate(statement.condition)
                    condition = cast_to_troof(
                        condition,
                        statement.condition.line_num
                    )

                    # TIL stops the loop when the condition becomes WIN
                    if statement.condition_type == TokenType.TIL and condition:
                        break

                    # WILE stops the loop when the condition becomes FAIL
                    elif statement.condition_type == TokenType.WILE and not condition:
                        break

                # Execute the statements inside the loop
                for nested_statement in statement.statements:
                    self.execute_statement(nested_statement)

                # Retrieve the current loop variable value
                current_value = self.environment.lookup(statement.variable)

                # The loop variable must be numeric
                if (not isinstance(current_value, (int, float))
                        or isinstance(current_value, bool)):
                    raise LolRuntimeError(
                        statement.line_num,
                        "Loop variable must contain a numeric value."
                    )

                # Apply the loop operation
                if statement.operation == TokenType.UPPIN:
                    self.environment.assign(
                        statement.variable,
                        current_value + 1
                    )
                    self._notify_update()
                elif statement.operation == TokenType.NERFIN:
                    self.environment.assign(
                        statement.variable,
                        current_value - 1
                    )
                    self._notify_update()

        except BreakSignal:
            # GTFO exits the current loop
            return

        finally:
            self.control_structure_depth -= 1

    def execute_visible(self, visible: Visible) -> None:
        """Evaluate and display the operands of a VISIBLE statement.

        Args:
            visible: AST node containing the output operands.
        """
        output_parts = []

        for operand in visible.operands:
            try:
                value = self.evaluate(operand)
                output_parts.append(cast_to_yarn(value))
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
            self._notify_update()
        except UndeclaredVariableError as e:
            raise SemanticError(assignment.line_num, e.message) from e
        except LolRuntimeError as e:
            raise LolRuntimeError(assignment.expression.line_num, e.message) from e

    def execute_typecast_assignment(self, statement: TypecastAssignment) -> None:
        """Update an existing variable for an IS NOW A statement."""
        try:
            value = self.environment.lookup(statement.variable)
            converted = cast_value(value, statement.target_type, statement.line_num)
            self.environment.assign(statement.variable, converted)
            self._notify_update()
        except UndeclaredVariableError as error:
            raise SemanticError(statement.line_num, error.message) from error

    def execute_gimmeh(self, gimmeh: Gimmeh) -> None:
        """Receive user input and store it in an existing variable.

        Args:
            gimmeh: AST node identifying the target variable.
        """
        try:
            value = self.read()
            self.write(value)
            self.environment.assign(gimmeh.variable, value)
            self._notify_update()
        except UndeclaredVariableError as e:
            raise SemanticError(gimmeh.line_num, e.message) from e

    def execute_function_definition(self, statement: FunctionDefinition) -> None:
        """Execute a function definition statement.

        Args:
            function_definition: AST node representing the function definition.
        """
        
        # Get current function scope
        current_scope = self.function_scopes[-1]

        # Register the function using its name
        current_scope[statement.name] = statement

    def find_function_definition(self, name: str, line_num: int) -> FunctionDefinition:
        """Find a function definition by name in the current scope.

        Args:
            name: The name of the function to find.
            line_num: The line number for error reporting.
        """

        # Check if the function exists in the current scope
        for scope in reversed(self.function_scopes):
            if name in scope:
                return scope[name]

        # If not found, raise an error
        raise LolRuntimeError(
            line_num,
            f"Function '{name}' is not defined in the current scope."
        )

    def bind_function_arguments(self, function: FunctionDefinition, arguments: list[Expression], line_num: int) -> dict[str, Value]:
        """Bind function arguments to their corresponding parameter names.

        Args:
            function: The function definition to bind arguments for.
            arguments: The list of argument expressions provided in the call.
            line_num: The line number for error reporting.

        Returns:
            A dictionary mapping parameter names to their evaluated values.
        """

        # Check if the no. of args matches the params
        if len(arguments) != len(function.parameters):
            raise LolRuntimeError(
                line_num,
                f"Function '{function.name}' expects {len(function.parameters)} argument(s), but {len(arguments)} were provided."
            )

        # Evaluate each argument and bind it to the corresponding parameter
        local_variables = {}
        for parameter, argument in zip(function.parameters, arguments):
            local_variables[parameter] = self.evaluate(argument)

        return local_variables

    def create_function_environment(self, local_variables: dict[str, Value]) -> Environment:
        """Create a new environment for function execution.

        Args:
            local_variables: A dictionary of local variables to initialize in the new environment.
        """

        # Create a new environment for the function
        function_environment = Environment()

        # Store the function params as local vars
        function_environment.variables = local_variables.copy()
        return function_environment

    def execute_return(self, statement: Return) -> None:
        """Execute a return statement within a function.

        Args:
            statement: AST node representing the return statement.
        """
        value = self.evaluate(statement.expression)
        raise ReturnSignal(value)

    def execute_function_call(self, expression: FunctionCall) -> Value:
        """Execute a function call expression."""

        # Find the function definition
        function = self.find_function_definition(expression.name, expression.line_num)

        # Evaluate and bind the function arguments
        local_variables = self.bind_function_arguments(
            function,
            expression.arguments,
            expression.line_num
        )

        # Save the caller's environment
        previous_environment = self.environment

        previous_control_depth = self.control_structure_depth
        self.control_structure_depth = 0

        # Save the caller's function execution state
        previous_function_state = self.inside_function

        # Create a separate environment for the function
        self.environment = self.create_function_environment(local_variables)

        # Create a new function-definition scope
        self.function_scopes.append({})

        # Mark that we are now executing a function
        self.inside_function = True

        try:
            # Execute the statements inside the function
            for statement in function.statements:
                self.execute_statement(statement)

        except ReturnSignal as result:
            return result.value
        except FunctionExitSignal:
            return None

        finally:
            # Restore the caller's environment
            self.environment = previous_environment
            self.function_scopes.pop()

            # Restore the caller's function execution state
            self.inside_function = previous_function_state
            self.control_structure_depth = previous_control_depth

        # Return NOOB if no FOUND YR or GTFO was encountered
        return None