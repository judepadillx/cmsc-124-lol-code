# LOLCode Interpreter

A lexical analyzer, syntax analyzer, and interpreter for **LOLCode**, with a graphical user interface. Built in **Python** for CMSC 124 (Design and Implementation of Programming Languages).

- **Group:** Group 3
- **Lab section:** ST3L
- **Members:** Lakeisha, Eliza, Jude

---

## Features

- Lexical analyzer: tokenizes `.lol` source files (keywords, identifiers, literals, comments)
- Syntax analyzer: parses tokens following the project grammar
- Interpreter: variables, `IT`, typecasting, arithmetic, boolean and comparison operations, `SMOOSH`, conditionals, switch-case, loops, functions
- GUI: source viewer, lexeme table, symbol table, output console, `GIMMEH` input

## Project Structure

```
lolcode-interpreter/
├── src/
│   ├── __init__.py          # source package marker
│   ├── ast_nodes.py         # AST node definitions
│   ├── errors.py            # custom exception classes
│   ├── gui_helper.py        # GUI integration helpers
│   ├── interpreter.py       # evaluation and semantics
│   ├── lexer.py             # lexical analyzer
│   ├── parser.py            # syntax analyzer (builds the AST)
│   ├── semantic_analyzer.py # semantic analysis
│   ├── tokens.py            # token definitions
│   └── values.py            # LOLCODE data types
├── tests/
│   ├── samples/             # sample .lol programs
│   └── test_*.py            # unit tests
├── main.py                  # GUI entry point
├── .gitignore
└── README.md
```

## Setup and Running

```bash
# 1. Clone the repository
git clone https://github.com/judepadillx/cmsc-124-lol-code.git
cd cmsc-124-lol-code

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Run the program
python main.py
```

**Python version:** 3.14.7

