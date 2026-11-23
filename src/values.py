from enum import Enum, auto
from decimal import Decimal, ROUND_DOWN, localcontext
import math
import re

from src.errors import LolRuntimeError
from src.tokens import TokenType


class DataType(Enum):
    """LOLCODE data types."""
    NUMBR = auto()
    NUMBAR = auto()
    YARN = auto()
    TROOF = auto()
    NOOB = auto()


Value = int | float | str | bool | None


def literal_value(kind: TokenType, text: str) -> Value:
    """Convert a literal token's text into a Python value."""
    if kind == TokenType.NUMBR_LITERAL:
        return int(text)
    elif kind == TokenType.NUMBAR_LITERAL:
        return float(text)
    elif kind == TokenType.YARN_LITERAL:
        return text[1:-1]  # remove the quotation marks
    elif kind == TokenType.TROOF_LITERAL:
        return text == "WIN"

    raise ValueError("Unsupported literal type.")


def cast_to_troof(value: Value, line_num: int = 0) -> bool:
    """Convert NOOB, zero and empty YARN to FAIL; other values to WIN."""
    if value is None:
        return False
    elif isinstance(value, bool):
        return value
    elif isinstance(value, (int, float)):
        return value != 0
    elif isinstance(value, str):
        return value != ""

    raise LolRuntimeError(line_num, "Cannot convert value to TROOF.")


def cast_to_yarn(value: Value, line_num: int = 0, allow_noob: bool = False) -> str:
    """Convert a value to YARN, truncating NUMBARs to two decimal places."""
    if value is None:
        if allow_noob:  # explicit casting of NOOB is allowed
            return ""
        raise LolRuntimeError(line_num, "Cannot implicitly convert NOOB to YARN.")

    elif isinstance(value, bool):
        return "WIN" if value else "FAIL"

    elif isinstance(value, float):
        if not math.isfinite(value):
            raise LolRuntimeError(line_num, "Cannot convert value to YARN.")
        number = Decimal(str(value))
        with localcontext() as context:
            # large numbers need more precision for two decimal places
            context.prec = max(28, number.adjusted() + 5)
            number = number.quantize(Decimal("0.01"), rounding=ROUND_DOWN)
        text = format(number, "f").rstrip("0").rstrip(".")
        # keep one decimal place so a NUMBAR such as 17.0 stays a NUMBAR in YARN form
        if "." not in text:
            return text + ".0"
        return text

    elif isinstance(value, (int, str)):
        return str(value)

    raise LolRuntimeError(line_num, "Cannot convert value to YARN.")


def _numeric_yarn(value: str, line_num: int) -> int | float:
    """Read a numeric YARN without accepting spaces or extra signs."""
    # numeric YARNs may have a decimal point, but not spaces or extra signs
    if re.fullmatch(r"-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value) is None:
        raise LolRuntimeError(line_num, "Cannot convert YARN to a number.")

    if "." in value:
        number = float(value)
        if not math.isfinite(number):
            raise LolRuntimeError(line_num, "Cannot convert YARN to a number.")
        return number
    return int(value)


def cast_to_number(value: Value, line_num: int = 0, allow_noob: bool = False) -> int | float:
    """Implicit numeric conversion, used by arithmetic expressions."""
    if value is None:
        if allow_noob:
            return 0
        raise LolRuntimeError(line_num, "Cannot implicitly convert NOOB to a number.")
    elif isinstance(value, bool):
        return 1 if value else 0
    elif isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise LolRuntimeError(line_num, "Cannot convert value to a number.")
        return value
    elif isinstance(value, str):
        return _numeric_yarn(value, line_num)

    raise LolRuntimeError(line_num, "Cannot convert value to a number.")


def cast_to_numbr(value: Value, line_num: int = 0, allow_noob: bool = False) -> int:
    """Convert a value to NUMBR, dropping any decimal portion."""
    number = cast_to_number(value, line_num, allow_noob)
    try:
        return int(number)
    except (ValueError, OverflowError) as error:
        raise LolRuntimeError(line_num, "Cannot convert value to NUMBR.") from error


def cast_to_numbar(value: Value, line_num: int = 0, allow_noob: bool = False) -> float:
    """Convert a value to NUMBAR."""
    number = cast_to_number(value, line_num, allow_noob)
    try:
        result = float(number)
        if not math.isfinite(result):
            raise ValueError("Number is too large.")
        return result
    except (ValueError, OverflowError) as error:
        raise LolRuntimeError(line_num, "Cannot convert value to NUMBAR.") from error


def cast_value(value: Value, target: DataType, line_num: int = 0) -> Value:
    """Explicitly convert a value, as with MAEK or IS NOW A."""
    if target == DataType.TROOF:
        return cast_to_troof(value, line_num)
    elif target == DataType.YARN:
        return cast_to_yarn(value, line_num, allow_noob=True)
    elif target == DataType.NUMBR:
        return cast_to_numbr(value, line_num, allow_noob=True)
    elif target == DataType.NUMBAR:
        return cast_to_numbar(value, line_num, allow_noob=True)
    elif target == DataType.NOOB:
        return None

    raise LolRuntimeError(line_num, "Unsupported type conversion.")


def comparison_equal(left: Value, right: Value) -> bool:
    """Compare values without implicit casting."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    elif isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    elif type(left) is type(right):
        return left == right
    return False

def get_data_type(value: Value) -> DataType:
    """Determine the LOLCODE data type of a value."""
    if isinstance(value, bool):
        return DataType.TROOF
    elif isinstance(value, int):
        return DataType.NUMBR
    elif isinstance(value, float):
        return DataType.NUMBAR
    elif isinstance(value, str):
        return DataType.YARN
    elif isinstance(value, None):
        return DataType.NOOB

    raise TypeError("Unsupported value type.")
    