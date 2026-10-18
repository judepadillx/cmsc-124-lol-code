from enum import Enum, auto
from dataclasses import dataclass
import re
from errors import LexerError, UnsupportedFileError
from pathlib import Path

class TokenType(Enum):
    """
        An enumeration of all possible token types in the LOLCODE lexer.
    """
    VARIABLE_IDENTIFIER = auto()
    FUNCTION_IDENTIFIER = auto()
    LOOP_IDENTIFIER = auto()
    NUMBR_LITERAL = auto()
    NUMBAR_LITERAL = auto()
    TROOF_LITERAL = auto()
    TYPE_LITERAL = auto()
    HAI = auto()
    KTHXBYE = auto()
    WAZZUP = auto()
    BUHBYE = auto()
    BTW = auto()
    OBTW = auto()
    TLDR = auto()
    I_HAS_A = auto()
    ITZ = auto()
    R = auto()
    SUM_OF = auto()
    DIFF_OF = auto()
    PRODUKT_OF = auto()
    QUOSHUNT_OF = auto()
    MOD_OF = auto()
    BIGGR_OF = auto()
    SMALLR_OF = auto()
    BOTH_OF = auto()
    EITHER_OF = auto()
    WON_OF = auto()
    NOT = auto()
    ANY_OF = auto()
    ALL_OF = auto()
    BOTH_SAEM = auto()
    DIFFRINT = auto()
    SMOOSH = auto()
    MAEK = auto()
    A = auto()
    IS_NOW_A = auto()
    VISIBLE = auto()
    GIMMEH = auto()
    O_RLY = auto()
    YA_RLY = auto()
    MEBBE = auto()
    NO_WAI = auto()
    OIC = auto()
    WTF = auto()
    OMG = auto()
    OMGWTF = auto()
    IM_IN_YR = auto()
    UPPIN = auto()
    NERFIN = auto()
    YR = auto()
    TIL = auto()
    WILE = auto()
    IM_OUTTA_YR = auto()
    HOW_IZ_I = auto()
    IF_U_SAY_SO = auto()
    GTFO = auto()
    FOUND_YR = auto()
    I_IZ = auto()
    MKAY = auto()
    NEWLINE = auto()
    PLUS = auto()
    AN = auto()

# The patterns for each token type
# [Note to Lakeisha]: Order of the patterns matters. I haven't ordered the patterns properly. The lexer will match the first pattern that fits, so more specific patterns should come before more general ones. Moreover, please remove (?<=\s|^) to our original lexeme patterns since python throws an error.
TOKEN_PATTERNS = [
    (TokenType.I_HAS_A, re.compile(r"I HAS A(?=\s|$)")),
    (TokenType.HAI, re.compile(r"HAI(?=\s|$)")),
    (TokenType.VISIBLE, re.compile(r"VISIBLE(?=\s|$)")),
    (TokenType.NEWLINE, re.compile(r"\r?\n")),
    (TokenType.ITZ, re.compile(r"ITZ(?=\s|$)")),
    (TokenType.KTHXBYE, re.compile(r"KTHXBYE(?=\s|$)")),
    (TokenType.VARIABLE_IDENTIFIER, re.compile(r"[A-Za-z][A-Za-z0-9_]*(?=\s|$)")),
    (TokenType.NUMBR_LITERAL, re.compile(r"\-?[0-9]+(?=\s|$)")),
]

@dataclass(frozen=True)
class Token():
    """
        A class for representing a token in the lexer. Each token has a type, a lexeme (the actual string matched), and the line number where it was found.
    """
    type: TokenType
    lexeme: str
    line_num: int

    def __str__(self):
        return f"[Token] ({self.type}, {self.lexeme}) at Line {self.line_num}"

def tokenize(code):
    """Scan LOLCode source text and print each token it finds.

    Walks the source left to right. At each position, tries the patterns
    in TOKEN_PATTERNS in priority order, and the first one that matches
    becomes the next token. Scanning continues from where that match ended.

    Args:
        code (str): The LOLCode source text to scan.

    Returns:
        A list of tokenized lexemes once successful.

    Note:
        Stops at the first position where no pattern matches and raises a LexerError exception.
    """

    spaces = re.compile(r"[ \t]")
    pos = 0
    line_count = 1
    tokens = []

    while pos < len(code):

        # Skip spaces
        while match := spaces.match(code, pos):
            pos = match.end()

        if pos == len(code):
            break

        # Try to tokenize
        for token_type, pattern in TOKEN_PATTERNS:
            if match := pattern.match(code, pos):
                # Create token for the current matched lexeme
                tokens.append(Token(token_type, match.group().replace("\n", ""), line_count))

                # Update current position to the last position of the matching character for the next iteration
                pos = match.end()

                # Increment line count if a new line has been encountered
                if token_type == TokenType.NEWLINE:
                    line_count += 1
                break
        else:
            # Get end of line position
            next_linebreak = code.find("\n", pos)
            if next_linebreak == -1:
                next_linebreak = len(code)

            # Print untokenizable line
            raise LexerError(f"Cannot tokenize on Line {line_count}.\n{code[pos:next_linebreak]}")

    return tokens

def run_lol_code(path):
    """Tries running a valid .lol code file.

    Args:
        path (Path): The LOLCode path file to run.
    """
        
    # Check if file is in valid format
    if path.suffix != ".lol":
        raise UnsupportedFileError("File type not supported. Allowed formats: .lol")

    # Read .lol file and tokenize
    with open(path, "r", encoding="utf-8") as file:
        content = file.read()

        tokenize(content)

# Test runs
# try:
#     for token in tokenize("HAI\nI HAS A age ITZ"):
#         print(token)
# except LexerError as e:
#     print(e)

# run_lol_code(Path("test/samples/test.lol"))

# Test runs
if __name__ == "__main__":
    try:
        for token in tokenize("HAI\nI HAS A age ITZ"):
            print(token)
    except LexerError as e:
        print(e)

    run_lol_code(Path("test/samples/test.lol"))