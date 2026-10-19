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
    YARN_LITERAL = auto()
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

# LOLCODE regular expression patterns
# The lexer checks patterns from top to bottom and uses the first match
# Keep keywords above VARIABLE_IDENTIFIER so they are not mistaken for names
TOKEN_PATTERNS = [
    # Comments
    (TokenType.BTW, re.compile(r"BTW(?=\s|$)[^\r\n]*")),
    (TokenType.OBTW, re.compile(r"OBTW(?=\s|$)")),
    (TokenType.TLDR, re.compile(r"TLDR(?=\s|$)")),

    # Multi-word keywords
    (TokenType.I_HAS_A, re.compile(r"I[ \t]+HAS[ \t]+A(?=\s|$)")),
    (TokenType.IS_NOW_A, re.compile(r"IS[ \t]+NOW[ \t]+A(?=\s|$)")),
    (TokenType.SUM_OF, re.compile(r"SUM[ \t]+OF(?=\s|$)")),
    (TokenType.DIFF_OF, re.compile(r"DIFF[ \t]+OF(?=\s|$)")),
    (TokenType.PRODUKT_OF, re.compile(r"PRODUKT[ \t]+OF(?=\s|$)")),
    (TokenType.QUOSHUNT_OF, re.compile(r"QUOSHUNT[ \t]+OF(?=\s|$)")),
    (TokenType.MOD_OF, re.compile(r"MOD[ \t]+OF(?=\s|$)")),
    (TokenType.BIGGR_OF, re.compile(r"BIGGR[ \t]+OF(?=\s|$)")),
    (TokenType.SMALLR_OF, re.compile(r"SMALLR[ \t]+OF(?=\s|$)")),
    (TokenType.BOTH_OF, re.compile(r"BOTH[ \t]+OF(?=\s|$)")),
    (TokenType.EITHER_OF, re.compile(r"EITHER[ \t]+OF(?=\s|$)")),
    (TokenType.WON_OF, re.compile(r"WON[ \t]+OF(?=\s|$)")),
    (TokenType.ALL_OF, re.compile(r"ALL[ \t]+OF(?=\s|$)")),
    (TokenType.ANY_OF, re.compile(r"ANY[ \t]+OF(?=\s|$)")),
    (TokenType.BOTH_SAEM, re.compile(r"BOTH[ \t]+SAEM(?=\s|$)")),
    (TokenType.O_RLY, re.compile(r"O[ \t]+RLY\?(?=\s|$)")),
    (TokenType.YA_RLY, re.compile(r"YA[ \t]+RLY(?=\s|$)")),
    (TokenType.NO_WAI, re.compile(r"NO[ \t]+WAI(?=\s|$)")),
    (TokenType.IM_IN_YR, re.compile(r"IM[ \t]+IN[ \t]+YR(?=\s|$)")),
    (TokenType.IM_OUTTA_YR, re.compile(r"IM[ \t]+OUTTA[ \t]+YR(?=\s|$)")),
    (TokenType.HOW_IZ_I, re.compile(r"HOW[ \t]+IZ[ \t]+I(?=\s|$)")),
    (TokenType.IF_U_SAY_SO, re.compile(r"IF[ \t]+U[ \t]+SAY[ \t]+SO(?=\s|$)")),
    (TokenType.FOUND_YR, re.compile(r"FOUND[ \t]+YR(?=\s|$)")),
    (TokenType.I_IZ, re.compile(r"I[ \t]+IZ(?=\s|$)")),

    # One-word keywords
    (TokenType.HAI, re.compile(r"HAI(?=\s|$)")),
    (TokenType.KTHXBYE, re.compile(r"KTHXBYE(?=\s|$)")),
    (TokenType.WAZZUP, re.compile(r"WAZZUP(?=\s|$)")),
    (TokenType.BUHBYE, re.compile(r"BUHBYE(?=\s|$)")),
    (TokenType.ITZ, re.compile(r"ITZ(?=\s|$)")),
    (TokenType.R, re.compile(r"R(?=\s|$)")),
    (TokenType.SMOOSH, re.compile(r"SMOOSH(?=\s|$)")),
    (TokenType.MAEK, re.compile(r"MAEK(?=\s|$)")),
    (TokenType.A, re.compile(r"A(?=\s|$)")),
    (TokenType.VISIBLE, re.compile(r"VISIBLE(?=\s|$)")),
    (TokenType.GIMMEH, re.compile(r"GIMMEH(?=\s|$)")),
    (TokenType.NOT, re.compile(r"NOT(?=\s|$)")),
    (TokenType.MKAY, re.compile(r"MKAY(?=\s|$)")),
    (TokenType.DIFFRINT, re.compile(r"DIFFRINT(?=\s|$)")),
    (TokenType.OIC, re.compile(r"OIC(?=\s|$)")),
    (TokenType.MEBBE, re.compile(r"MEBBE(?=\s|$)")),
    (TokenType.WTF, re.compile(r"WTF\?(?=\s|$)")),
    (TokenType.OMGWTF, re.compile(r"OMGWTF(?=\s|$)")),
    (TokenType.OMG, re.compile(r"OMG(?=\s|$)")),
    (TokenType.UPPIN, re.compile(r"UPPIN(?=\s|$)")),
    (TokenType.NERFIN, re.compile(r"NERFIN(?=\s|$)")),
    (TokenType.YR, re.compile(r"YR(?=\s|$)")),
    (TokenType.TIL, re.compile(r"TIL(?=\s|$)")),
    (TokenType.WILE, re.compile(r"WILE(?=\s|$)")),
    (TokenType.GTFO, re.compile(r"GTFO(?=\s|$)")),
    (TokenType.AN, re.compile(r"AN(?=\s|$)")),

    # Type names, such as NUMBR in MAEK x A NUMBR
    (TokenType.TYPE_LITERAL, re.compile(r"(?:NOOB|NUMBR|NUMBAR|YARN|TROOF)(?=\s|$)")),

    # Literals (decimals before integers)
    (TokenType.TROOF_LITERAL, re.compile(r"(?:WIN|FAIL)(?=\s|$)")),
    (TokenType.YARN_LITERAL, re.compile(r'"[^"\r\n]*"(?=\s|$)')),
    (TokenType.NUMBAR_LITERAL, re.compile(r"-?[0-9]+\.[0-9]+(?=\s|$)")),
    (TokenType.NUMBR_LITERAL, re.compile(r"-?[0-9]+(?=\s|$)")),

    # Symbol and line breaks
    (TokenType.PLUS, re.compile(r"\+(?=\s|$)")),
    (TokenType.NEWLINE, re.compile(r"\r?\n")),

    # This is last because valid identifiers can resemble keywords
    (TokenType.VARIABLE_IDENTIFIER,
     re.compile(r"[A-Za-z][A-Za-z0-9_]*(?=\s|$)")),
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

        # Tokenize
        for token_type, pattern in TOKEN_PATTERNS:
            if match := pattern.match(code, pos):
                # Comments are ignored, but they still affect line numbers
                if token_type == TokenType.BTW:
                    pos = match.end()

                elif token_type == TokenType.OBTW:
                    # OBTW must not follow another statement on the same line
                    line_start = code.rfind("\n", 0, pos) + 1
                    if code[line_start:pos].strip():
                        raise LexerError(f"Invalid OBTW on Line {line_count}.")

                    # Move through the comment until a TLDR line is found
                    comment_pos = code.find("\n", match.end())
                    if comment_pos == -1:
                        raise LexerError(f"Missing TLDR on Line {line_count}.")

                    comment_pos += 1
                    found_tldr = False
                    while comment_pos < len(code):
                        line_end = code.find("\n", comment_pos)
                        if line_end == -1:
                            line_end = len(code)

                        comment_line = code[comment_pos:line_end].strip()
                        words = comment_line.split(maxsplit=1)
                        if words and words[0] == "TLDR":
                            # Only an optional BTW comment may follow TLDR
                            if len(words) == 2 and not (
                                words[1] == "BTW" or words[1].startswith("BTW ")
                            ):
                                raise LexerError("Invalid TLDR line in comment.")
                            found_tldr = True
                            break

                        comment_pos = line_end + 1

                    if not found_tldr:
                        raise LexerError(f"Missing TLDR on Line {line_count}.")

                    line_count += code[pos:line_end].count("\n")
                    pos = line_end

                elif token_type == TokenType.TLDR:
                    raise LexerError(f"Unexpected TLDR on Line {line_count}.")

                else:
                    # Create a token using the existing Token class
                    tokens.append(Token(token_type, match.group().replace("\n", ""), line_count))
                    pos = match.end()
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

# Test the scanner using the sample LOLCODE files
if __name__ == "__main__":
    run_lol_code(Path("test/samples/variables.lol"))
    run_lol_code(Path("test/samples/math.lol"))
    run_lol_code(Path("test/samples/if_switch.lol"))
    run_lol_code(Path("test/samples/loops.lol"))
    print("All four sample files were tokenized successfully.")
