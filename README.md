# LOLCode Interpreter

A lexical analyzer, syntax analyzer, and interpreter for **LOLCode**, with a graphical user interface. Built in **Python** for CMSC 124 (Design and Implementation of Programming Languages).

- **Group:** Group 3
- **Lab section:** ST3L
- **Members:** Lakeisha, Eliza, Jude

---

## Table of Contents

1. [Features](#features)
2. [Project Structure](#project-structure)
3. [Setup and Running](#setup-and-running)
4. [Team Roles](#team-roles)
5. [Collaboration Guidelines](#collaboration-guidelines)
   - [Branching](#branching)
   - [Branch Naming](#branch-naming)
   - [Commit Messages](#commit-messages)
   - [Pull Requests](#pull-requests)
   - [Code Review](#code-review)
   - [Python Style and Naming](#python-style-and-naming)
6. [Testing](#testing)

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

## Team Roles
### Lexical Analyzer (Lexer)
| Member	| Field | Owns | Tasks |
| -- | -- | -- | -- |
| Jude | scanner | src/lexer.py | The Token class, the scan loop that walks the source left to right, whitespace skipping, line-number tracking, and an error for text that matches no pattern |
| Lakeisha | patterns	| The pattern table | Turn the PR01 regexes into an ordered table. Handle multi-word keywords, YARN with spaces, and BTW and OBTW...TLDR comments |
| Eliza | tests and GUI | tests/ and the token view |	Write the expected token list for each of the four sample programs, plus unit tests. Build the lexeme table view for the GUI, which just displays a list of tokens |

```mermaid
flowchart TD
    K["Kickoff (all)<br/>Token fields, type names"]
    A["Jude: scanner<br/>Scan loop, line numbers"]
    B["Lakeisha: patterns<br/>Regex table, comments"]
    C["Eliza: tests and GUI<br/>Test cases, token table"]
    M["Combine (all)<br/>Run lexer on samples"]
    X["Compare output<br/>Actual vs expected tokens"]
    D{"Tokens match?"}
    Z["Lexer done<br/>Hand tokens to parser"]

    K --> A
    K --> B
    K --> C
    A --> M
    B --> M
    C --> M
    M --> X
    X --> D
    D -- "No: fix bugs" --> X
    D -- "Yes" --> Z

    classDef track fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef step fill:#F1EFE8,stroke:#5F5E5A,color:#444441
    class A,B,C track
    class K,M,X,D,Z step
```

### Syntax Analyzer (Parser)

| Member	| Field | Owns | Tasks |
|---|---|---|---|
| Jude | structure | `src/parser.py` skeleton, program structure, simple statements, GUI hookup | Push the skeleton first: a `Parser` class with `peek`, `advance` and `expect` helpers, and a `ParserError` in `errors.py` that reports the line, what was expected and what was found. Then parse `<program>`, `WAZZUP`, declarations, `VISIBLE`, `GIMMEH`, `R` and `IS NOW A`. Show the parse result and errors in the GUI console. |
| Lakeisha | expressions | Expression part of `parser.py` | Arithmetic, boolean and comparison operations, `SMOOSH`, `MAEK`, `ALL OF` / `ANY OF` with `MKAY`, function-call expressions, and the nesting rules. |
| Eliza | control flow | Flow-control part of `parser.py` | `O RLY?` / `YA RLY` / `NO WAI` / `OIC`, `WTF?` / `OMG` / `OMGWTF`, loops, function definitions, `FOUND YR` and `GTFO`. |

Every member also writes tests for their own part: valid programs, and invalid programs that must be rejected.

#### Handoffs

- **Jude → Lakeisha and Eliza:** the parser skeleton (helpers and `ParserError`). Jude pushes it first, so Lakeisha and Eliza can start.
- **Lakeisha → Jude and Eliza:** a function that parses one expression, used wherever a statement needs a value.
- **Eliza → Jude:** function definitions, which Jude's program-level parser calls before `HAI` and after `KTHXBYE`.
- **All → Jude:** each part gets merged through a pull request and connected to the GUI by Jude.

#### Strictness rules

1. Stop at the first error and report the line, what was expected and what was found.
2. `HAI` comes first and `KTHXBYE` last, with only comments and functions outside them.
3. `WAZZUP` appears once, right after `HAI`, and `I HAS A` is only allowed inside it.
4. Every statement ends in a `NEWLINE`, and no tokens may be left over.
5. Operations need the exact operand count, `AN` between operands, and `MKAY` for `ALL OF`, `ANY OF` and function calls.
6. `ALL OF` / `ANY OF` can't nest in each other, and `SMOOSH`, `ALL OF` and `ANY OF` can't be operands of other operations.
7. Blocks need the correct order and closing keyword, `GTFO` only inside a loop, switch or function, `FOUND YR` only inside a function, and matching loop labels.

```mermaid
flowchart TD
    K["Kickoff (all)<br/>Parser design decisions"]
    S["Jude: parser skeleton<br/>Cursor, errors, AST nodes"]
    A["Jude: statements<br/>Program, declarations"]
    B["Lakeisha: expressions<br/>Operators, nesting rules"]
    C["Eliza: control flow<br/>Loops, switch, functions"]
    I["Integrate (all)<br/>Parser, GUI, strict tests"]
    D{"Strict tests pass?"}
    Z["Parser done<br/>Ready for interpreter"]

    K --> S
    S --> A
    S --> B
    S --> C
    A --> I
    B --> I
    C --> I
    I --> D
    D -- "No: fix bugs" --> I
    D -- "Yes" --> Z

    classDef track fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef step fill:#F1EFE8,stroke:#5F5E5A,color:#444441
    class A,B,C track
    class K,S,I,D,Z step
```

### Semantic Analyzer (Interpreter)

| Member | Field | Owns | Tasks |
|---|---|---|---|
| Jude | skeleton, statements, gui | `src/interpreter.py` skeleton, `Environment`, program-level execution, semantic checks, `main.py` and `src/gui_helper.py` | Push the skeleton first: an `Interpreter` class with a dispatch table from node class to method, an `Environment` (variables and `IT`), and `SemanticError` / `LolRuntimeError` in `errors.py`. Then run a `Program` (declarations, statements, function hoisting), `VISIBLE`, `GIMMEH`, `R` and `IS NOW A`. Add the semantic check pass (undeclared and duplicate variables, undefined functions, wrong argument count). Connect the Run button to lexer, parser and interpreter, with console output, `GIMMEH` input and a live symbol table. |
| Lakeisha | expressions | `src/values.py` and the expression part of `src/interpreter.py` | Value helpers and `evaluate(node)`: literal conversion, all typecasting rules, `MAEK`, arithmetic with NUMBR / NUMBAR results, boolean and comparison operations, `SMOOSH`, `+` concatenation, and `ALL OF` / `ANY OF`. |
| Eliza | control flow | Flow-control and function part of `src/interpreter.py` | `O RLY?` / `YA RLY` / `NO WAI` / `OIC`, `WTF?` / `OMG` / `OMGWTF` with fall-through, loops (`UPPIN` / `NERFIN`, `TIL` / `WILE`, `GTFO`), function definitions and calls (local scope, pass by value, `FOUND YR`, return value into `IT`). |

Every member also writes tests for their own part: programs with expected output, and programs that must fail with a `SemanticError` or `LolRuntimeError`.

#### Design decisions

**Two kinds of error:** `SemanticError` for problems found before running (undeclared variable, duplicate declaration, undefined function, wrong argument count) and `LolRuntimeError` for problems found while running (failed cast, division by zero). The semantic check runs first.

#### Handoffs

- **Jude → Lakeisha and Eliza:** the interpreter skeleton (dispatch table, `Environment`, error classes). Jude pushes it first, so Lakeisha and Eliza can start.
- **Lakeisha → Jude and Eliza:** `evaluate(node)` and the cast helpers in `src/values.py`. Jude uses them for `ITZ`, `R` and `VISIBLE`, and Eliza uses them for conditions and loop checks.
- **Eliza → Jude:** the function table and the call mechanism, which Jude's program runner uses to hoist function definitions before running.
- **All → Jude:** each part gets merged through a pull request and connected to the GUI by Jude.

#### Semantic rules

1. Every variable is declared in `WAZZUP` before use. Using an undeclared variable or declaring one twice is an error, reported with its line.
2. Variables are dynamically typed, and an uninitialized variable is `NOOB`, which only casts implicitly to TROOF.
3. Arithmetic casts YARN and TROOF operands to numbers. The result is NUMBR when both operands are NUMBR and NUMBAR otherwise. A failed cast, or division or modulo by zero, is an error.
4. Comparisons do no implicit typecasting. NUMBRs compare as integers and NUMBARs as floats.
5. Boolean operations cast their operands to TROOF.
6. `SMOOSH` and `VISIBLE` cast their operands to YARN, with NUMBAR truncated to two decimals, and `VISIBLE` adds a newline.
7. `GIMMEH` stores a YARN in a declared variable.
8. An expression statement stores its result in `IT`, and `O RLY?` and `WTF?` read `IT`.
9. `MAEK` returns the converted value without changing the variable. `IS NOW A` and `R MAEK` change the variable.
10. Loops need a declared numeric variable. `TIL` repeats while the condition is FAIL and `WILE` while it is WIN, and `GTFO` exits.
11. Functions only see their own parameters and locals, and arguments are passed by value. `FOUND YR` returns a value, `GTFO` returns NOOB, and the return value is stored in `IT`.
12. The first error stops execution and reports its line.

```mermaid
flowchart TD
    K["Kickoff (all)<br/>Value types, error names"]
    S["Jude: interpreter skeleton<br/>Environment, IT, errors"]
    A["Jude: statements and GUI<br/>Run button, console, I/O"]
    B["Lakeisha: expressions<br/>Casting, operators"]
    C["Eliza: control flow<br/>Loops, switch, functions"]
    I["Integrate (all)<br/>Interpreter, GUI, samples"]
    D{"Samples give expected output?"}
    Z["Interpreter done<br/>Ready to submit"]

    K --> S
    S --> A
    S --> B
    S --> C
    A --> I
    B --> I
    C --> I
    I --> D
    D -- "No: fix bugs" --> I
    D -- "Yes" --> Z

    classDef track fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef step fill:#F1EFE8,stroke:#5F5E5A,color:#444441
    class A,B,C track
    class K,S,I,D,Z step
```

## Collaboration Guidelines

### Branching

We use **GitHub Flow**, which suits a small team and a short deadline.

- `main` is always stable and runnable. **Never commit directly to `main`.**
- Every change is made on a short-lived branch created from the latest `main`.
- Changes go back into `main` only through a reviewed pull request.
- Delete the branch after it is merged.

```bash
git checkout main
git pull origin main
git checkout -b feature/lexer-multiword-keywords
# ...work, commit...
git push -u origin feature/lexer-multiword-keywords
# open a pull request on GitHub
```

Pull from `main` often so your branch doesn't drift:

```bash
git checkout main && git pull origin main
git checkout your-branch && git merge main
```

### Branch Naming

Format: `<type>/<short-description>`

- All lowercase, words separated by hyphens (kebab-case)
- Short but descriptive; no spaces or personal names

| Type | Use for | Example |
|---|---|---|
| `feature/` | New functionality | `feature/parser-if-then` |
| `fix/` | Bug fixes | `fix/numbar-regex` |
| `refactor/` | Restructuring without changing behavior | `refactor/token-class` |
| `docs/` | Documentation only | `docs/update-readme` |
| `test/` | Adding or changing tests | `test/typecasting-cases` |
| `chore/` | Setup, tooling, config | `chore/add-gitignore` |

### Commit Messages

We follow the **Conventional Commits** format:

```
<type>(<scope>): <short summary>

[optional body: what and why]
```

**Rules**

- Use the **imperative mood**: "add", "fix", "update", not "added" or "fixes"
- Keep the summary at **72 characters or fewer**, with no trailing period
- Lowercase after the colon
- One logical change per commit
- Use the body to explain **why**, if it isn't obvious

**Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Scopes** (match the module): `lexer`, `parser`, `interpreter`, `gui`, `grammar`, `tests`

**Examples**

```
feat(lexer): tokenize multi-word keywords
fix(lexer): correct NUMBAR regex for leading decimals
feat(interpreter): implement implicit IT variable
refactor(parser): extract expression parsing into helper
test(interpreter): add typecasting cases for YARN to NUMBR
docs: add setup instructions to README
chore: add .gitignore for Python
```

**Avoid**

```
update stuff
fixed bug
final version
asdf
```

### Pull Requests

- **Title:** same format as a commit message, e.g. `feat(parser): parse switch-case statements`
- Keep pull requests **small and focused**, with one feature or fix each
- In the description, say **what** changed, **why**, and **how to test it**
- Link related issues (`Closes #12`)
- Make sure the program runs and tests pass before requesting review
- Resolve merge conflicts in your branch, not on `main`

Suggested description template:

```markdown
## What
Short summary of the change.

## Why
The problem or requirement it addresses.

## How to test
Steps or a sample .lol file to try.
```

### Code Review

- Every pull request needs **at least one approval** from a teammate before merging
- Review within a day if possible, because the deadline is short
- Comment on the code, not the person, and explain the reason behind suggestions
- The author makes the changes and resolves comments; the reviewer approves
- Prefer **Squash and merge** to keep `main` history clean

### Python Style and Naming

We follow **PEP 8**.

| Element | Convention | Example |
|---|---|---|
| Files and modules | `snake_case` | `ast_nodes.py` |
| Functions and variables | `snake_case` | `parse_expression()`, `token_list` |
| Classes | `PascalCase` | `Lexer`, `BinaryOpNode` |
| Constants | `UPPER_SNAKE_CASE` | `KEYWORDS`, `MAX_LINE_LENGTH` |
| Private members | leading underscore | `_advance()` |

Other conventions:

- 4 spaces for indentation (no tabs)
- Line length up to 79 characters, 99 at most
- Add docstrings to modules, classes, and public functions
- Use type hints where practical
- Don't leave commented-out code or stray `print()` debugging in commits
- Never commit `__pycache__/`, `venv/`, or IDE files. Keep them in `.gitignore`

---

## Testing

From the repository root, run the test suite with:

```bash
python -m unittest discover -s tests -t .
```

Run your tests before opening a pull request.
