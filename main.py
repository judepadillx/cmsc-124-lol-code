"""
GUI Main File
Utilizes tkinter to create GUI"""

# Imports
import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from src.lexer import tokenize
from src.errors import (
    LexerError, 
    ParserError, 
    UnsupportedFileError, 
    SemanticError, 
    LolRuntimeError,
)
from src.parser import Parser
from src.parse_tree import ParseTreeParser
from src.ast_nodes import Operand
from src.interpreter import Interpreter
from src.values import get_data_type
from src.tokens import TokenType


class LOLCODEGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCODE Interpreter - Lexical Analyzer")
        self.root.geometry("1200x760")
        self.root.minsize(900, 600)
        self.current_path = None

        self.build_layout()
        self.apply_theme()
        self.highlight_syntax()

    def build_layout(self):
        # Main Container
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True)

        # Console Split
        main_container = ttk.Panedwindow(container, orient=tk.VERTICAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Tables Split
        main = ttk.Panedwindow(main_container, orient=tk.HORIZONTAL)
        main_container.add(main, weight=4)

        # Left Panel
        left_panel = ttk.Frame(main, padding=6)
        main.add(left_panel, weight=3)

        # File Bar
        file_bar = ttk.Frame(left_panel)
        file_bar.pack(side=tk.TOP, fill=tk.X, pady=(0, 6))

        self.file_label = ttk.Label(file_bar, text="No file selected", anchor="w")
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(file_bar, text="Browse...", command=self.open_file).pack(side=tk.RIGHT)

        # Editor Container
        editor_container = ttk.Frame(left_panel)
        editor_container.pack(fill=tk.BOTH, expand=True)

        # Editor gets flexible space.
        # Button row keeps its required height.
        editor_container.rowconfigure(0, weight=1)
        editor_container.rowconfigure(1, weight=0)
        editor_container.columnconfigure(0, weight=1)

        # Code Editor
        editor_frame = ttk.LabelFrame(editor_container, text="Code Editor", padding=5)
        editor_frame.grid(row=0, column=0, sticky="nsew")

        self.line_numbers = tk.Text(
            editor_frame, width=4, state=tk.DISABLED, takefocus=0,
            font=("Consolas", 11), background="#f0f0f0",
            foreground="#666666", wrap=tk.NONE, cursor="arrow"
        )
        self.line_numbers.tag_configure("right", justify="right")

        self.editor = tk.Text(editor_frame, wrap=tk.NONE, undo=True, font=("Consolas", 11))

        self.editor_scroll_y = ttk.Scrollbar(
            editor_frame, orient=tk.VERTICAL, command=self.scroll_both
        )

        editor_scroll_x = ttk.Scrollbar(
            editor_frame, orient=tk.HORIZONTAL, command=self.editor.xview
        )

        self.editor.configure(
            yscrollcommand=self.on_editor_scroll,
            xscrollcommand=editor_scroll_x.set
        )

        self.line_numbers.grid(row=0, column=0, sticky="ns")
        self.editor.grid(row=0, column=1, sticky="nsew")
        self.editor_scroll_y.grid(row=0, column=2, sticky="ns")
        editor_scroll_x.grid(row=1, column=1, sticky="ew")

        editor_frame.rowconfigure(0, weight=1)
        editor_frame.columnconfigure(1, weight=1)

        self.editor.bind("<KeyRelease>", self.update_line_numbers)
        self.editor.bind("<KeyRelease>", self.highlight_syntax, add="+")
        self.editor.bind("<Button-3>", self.right_click)
        self.update_line_numbers()
        self.editor.bind("<<Paste>>", self.highlight_syntax, add="+")
        self.editor.bind("<<Cut>>", self.highlight_syntax, add="+")

        # Editor Action Buttons
        run_bar = ttk.Frame(editor_container)
        run_bar.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        ttk.Button(run_bar, text="Run / Tokenize", command=self.run_lexer, style="Accent.TButton").pack(side=tk.LEFT)
        ttk.Button(run_bar, text="Show Parse Tree", command=self.show_parse_tree).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(run_bar, text="Clear Console", command=self.clear_console).pack(side=tk.LEFT, padx=(8, 0))

        # Right Panel
        right_panel = ttk.Frame(main, padding=6)
        main.add(right_panel, weight=4)

        # Resizable Tables
        table_split = ttk.Panedwindow(right_panel, orient=tk.VERTICAL)
        table_split.pack(fill=tk.BOTH, expand=True)

        # Lexeme Tables
        lexeme_frame = ttk.LabelFrame(table_split, text="List of Tokens / Lexemes", padding=5)
        table_split.add(lexeme_frame, weight=3)

        self.lexeme_table = self.make_table(
            lexeme_frame,
            columns=("lexeme", "classification", "line"),
            headings=("Lexeme", "Classification", "Line"),
            widths=(180, 220, 55)
        )

        # Symbol Table
        symbol_frame = ttk.LabelFrame(table_split, text="Symbol Table", padding=5)
        table_split.add(symbol_frame, weight=2)

        self.symbol_table = self.make_table(
            symbol_frame,
            columns=("variable", "value", "classification"),
            headings=("Variable", "Value", "Data Type"),
            widths=(150, 150, 170)
        )

        # Console
        bottom = ttk.LabelFrame(main_container, text="Console / Program I/O", padding=6)
        main_container.add(bottom, weight=1)

        # Console gets flexible space.
        # Input row keeps its required height.
        bottom.rowconfigure(0, weight=1)
        bottom.rowconfigure(1, weight=0)
        bottom.columnconfigure(0, weight=1)

        # Console Input
        console_frame = ttk.Frame(bottom)
        console_frame.grid(row=0, column=0, sticky="nsew")

        self.console = tk.Text(
            console_frame, height=7, wrap=tk.WORD,
            state=tk.DISABLED, font=("Consolas", 10)
        )

        console_scroll = ttk.Scrollbar(
            console_frame, orient=tk.VERTICAL, command=self.console.yview
        )

        self.console.configure(yscrollcommand=console_scroll.set)

        self.console.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        console_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Input Row
        input_frame = ttk.Frame(bottom)
        input_frame.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        input_frame.columnconfigure(1, weight=1)

        ttk.Label(input_frame, text="Input:").grid(row=0, column=0, padx=(0, 6))

        self.input_var = tk.StringVar()
        self.input_entry = ttk.Entry(input_frame, textvariable=self.input_var)
        self.input_entry.bind("<Return>", lambda event: self.submit_input())
        self.input_entry.grid(row=0, column=1, sticky="ew")

        self.input_done = tk.BooleanVar(value=False)

        ttk.Button(input_frame, text="Submit", command=self.submit_input).grid(
            row=0, column=2, padx=(6, 0)
        )

    def right_click(self, event):
        menu = tk.Menu(self.root, tearoff=0)

        menu.add_command(
            label="Cut",
            command=lambda: (
                self.editor.event_generate("<<Cut>>"),
                self.root.after_idle(self.highlight_syntax)
        ))
        menu.add_command(label="Copy", command=lambda: self.editor.event_generate("<<Copy>>"))
        menu.add_command(
            label="Paste",
            command=lambda: (
                self.editor.event_generate("<<Paste>>"),
                self.root.after_idle(self.highlight_syntax),
                self.root.after_idle(self.update_line_numbers)
        ))
        menu.add_separator()
        menu.add_command(label="Select All", command=lambda: self.editor.tag_add("sel", "1.0", tk.END))

        menu.tk_popup(event.x_root, event.y_root)

    def apply_theme(self):
        # Retro Theme

        # Color palette
        self.colors = {
            "background": "#151525",
            "panel": "#22213A",
            "editor": "#10101C",
            "line_numbers": "#19192B",
            "mint": "#70F5C4",
            "purple": "#A78BFA",
            "orange": "#FFB86B",
            "text": "#E6E6F0",
            "muted": "#85859E",
            "border": "#454263",
            "selection": "#454263",
        }

        # Use a pixel font/Consolas
        available_fonts = tkfont.families(self.root)

        if "Press Start 2P" in available_fonts:
            heading_font = "Press Start 2P"
        else:
            heading_font = "Consolas"

        # Configure ttk styles
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(
            ".",
            background=self.colors["background"],
            foreground=self.colors["text"],
            font=("Consolas", 10)
        )

        style.configure(
            "TFrame",
            background=self.colors["background"]
        )

        style.configure(
            "TLabelframe",
            background=self.colors["panel"],
            bordercolor=self.colors["border"],
            relief="solid",
            borderwidth=1
        )

        style.configure(
            "TLabelframe.Label",
            background=self.colors["panel"],
            foreground=self.colors["mint"],
            font=(heading_font, 9, "bold")
        )

        style.configure(
            "TLabel",
            background=self.colors["background"],
            foreground=self.colors["text"],
            font=("Consolas", 10)
        )

        style.configure(
            "TButton",
            background=self.colors["panel"],
            foreground=self.colors["mint"],
            bordercolor=self.colors["mint"],
            lightcolor=self.colors["mint"],
            darkcolor=self.colors["panel"],
            font=(heading_font, 8, "bold"),
            padding=(10, 7),
            relief="raised"
        )

        style.map(
            "TButton",
            background=[
                ("active", self.colors["mint"]),
                ("pressed", self.colors["purple"])
            ],
            foreground=[
                ("active", self.colors["background"]),
                ("pressed", self.colors["background"])
            ]
        )

        # Special style for the main Run button
        style.configure(
            "Accent.TButton",
            background=self.colors["mint"],
            foreground=self.colors["background"],
            bordercolor=self.colors["mint"],
            font=(heading_font, 8, "bold"),
            padding=(10, 7)
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", self.colors["orange"]),
                ("pressed", self.colors["purple"])
            ]
        )

        # Input fields
        style.configure(
            "TEntry",
            fieldbackground=self.colors["editor"],
            foreground=self.colors["mint"],
            insertcolor=self.colors["mint"],
            bordercolor=self.colors["border"],
            padding=6
        )

        # Tables
        style.configure(
            "Treeview",
            background=self.colors["editor"],
            fieldbackground=self.colors["editor"],
            foreground=self.colors["text"],
            rowheight=27,
            font=("Consolas", 10),
            bordercolor=self.colors["border"],
            relief="flat"
        )

        style.configure(
            "Treeview.Heading",
            background=self.colors["panel"],
            foreground=self.colors["mint"],
            font=(heading_font, 8, "bold"),
            relief="flat",
            padding=7
        )

        style.map(
            "Treeview",
            background=[("selected", self.colors["selection"])],
            foreground=[("selected", self.colors["mint"])]
        )

        style.map(
            "Treeview.Heading",
            background=[("active", self.colors["border"])]
        )

        # Scrollbars
        style.configure(
            "Vertical.TScrollbar",
            background=self.colors["panel"],
            troughcolor=self.colors["editor"],
            bordercolor=self.colors["border"],
            arrowcolor=self.colors["mint"]
        )

        style.configure(
            "Horizontal.TScrollbar",
            background=self.colors["panel"],
            troughcolor=self.colors["editor"],
            bordercolor=self.colors["border"],
            arrowcolor=self.colors["mint"]
        )

        # Main window
        self.root.configure(bg=self.colors["background"])

        # Code editor
        self.editor.configure(
            background=self.colors["editor"],
            foreground=self.colors["text"],
            insertbackground=self.colors["mint"],
            selectbackground=self.colors["selection"],
            selectforeground=self.colors["mint"],
            font=("Consolas", 12),
            padx=8,
            pady=8,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["mint"]
        )

        # Line numbers
        self.line_numbers.configure(
            background=self.colors["line_numbers"],
            foreground=self.colors["muted"],
            font=("Consolas", 12),
            padx=8,
            pady=8,
            borderwidth=0
        )

        # Console
        self.console.configure(
            background=self.colors["editor"],
            foreground=self.colors["mint"],
            insertbackground=self.colors["mint"],
            selectbackground=self.colors["selection"],
            font=("Consolas", 11),
            padx=8,
            pady=8,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["purple"]
        )

        # File label
        self.file_label.configure(
            foreground=self.colors["orange"],
            font=("Consolas", 10, "bold")
        )

        # Syntax highlighting colors
        self.editor.tag_configure(
    "keyword",
    foreground=self.colors["purple"],
    font=("Consolas", 12, "bold")
)

        self.editor.tag_configure(
            "string",
            foreground=self.colors["orange"]
        )

        self.editor.tag_configure(
            "literal",
            foreground=self.colors["mint"],
            font=("Consolas", 12, "bold")
        )

        self.editor.tag_configure(
            "number",
            foreground="#80C7FF"
        )

        self.editor.tag_configure(
            "identifier",
            foreground=self.colors["text"]
        )

    def highlight_syntax(self, event=None):
        code = self.editor.get("1.0", "end-1c")

        # Clear previous highlighting
        tags = (
            "keyword",
            "string",
            "literal",
            "number",
            "comment",
            "identifier",
        )

        for tag in tags:
            self.editor.tag_remove(tag, "1.0", tk.END)

        try:
            tokens = tokenize(code)
        except LexerError:
            # Still highlight valid tokens before an incomplete or invalid section.
            # The lexer raises on the first invalid section, so avoid partial
            # highlighting based on an incomplete token list.
            return

        keyword_types = {
            TokenType.HAI,
            TokenType.KTHXBYE,
            TokenType.WAZZUP,
            TokenType.BUHBYE,
            TokenType.I_HAS_A,
            TokenType.ITZ,
            TokenType.R,
            TokenType.SUM_OF,
            TokenType.DIFF_OF,
            TokenType.PRODUKT_OF,
            TokenType.QUOSHUNT_OF,
            TokenType.MOD_OF,
            TokenType.BIGGR_OF,
            TokenType.SMALLR_OF,
            TokenType.BOTH_OF,
            TokenType.EITHER_OF,
            TokenType.WON_OF,
            TokenType.NOT,
            TokenType.ANY_OF,
            TokenType.ALL_OF,
            TokenType.BOTH_SAEM,
            TokenType.DIFFRINT,
            TokenType.SMOOSH,
            TokenType.MAEK,
            TokenType.A,
            TokenType.IS_NOW_A,
            TokenType.VISIBLE,
            TokenType.GIMMEH,
            TokenType.O_RLY,
            TokenType.YA_RLY,
            TokenType.MEBBE,
            TokenType.NO_WAI,
            TokenType.OIC,
            TokenType.WTF,
            TokenType.OMG,
            TokenType.OMGWTF,
            TokenType.IM_IN_YR,
            TokenType.UPPIN,
            TokenType.NERFIN,
            TokenType.YR,
            TokenType.TIL,
            TokenType.WILE,
            TokenType.IM_OUTTA_YR,
            TokenType.HOW_IZ_I,
            TokenType.IF_U_SAY_SO,
            TokenType.GTFO,
            TokenType.FOUND_YR,
            TokenType.I_IZ,
            TokenType.MKAY,
            TokenType.AN,
            TokenType.PLUS,
        }

        literal_types = {
            TokenType.TROOF_LITERAL,
            TokenType.TYPE_LITERAL,
        }

        # Locate tokens in their original source order.
        search_pos = 0

        for token in tokens:
            if token.type == TokenType.NEWLINE:
                search_pos = code.find("\n", search_pos)
                if search_pos == -1:
                    break
                search_pos += 1
                continue

            lexeme = token.lexeme.replace("\\\n", "\n")

            start = code.find(lexeme, search_pos)

            if start == -1:
                continue

            end = start + len(lexeme)
            start_index = f"1.0 + {start} chars"
            end_index = f"1.0 + {end} chars"

            if token.type in keyword_types:
                tag = "keyword"

            elif token.type == TokenType.YARN_LITERAL:
                tag = "string"

            elif token.type in literal_types:
                tag = "literal"

            elif token.type in {
                TokenType.NUMBR_LITERAL,
                TokenType.NUMBAR_LITERAL,
            }:
                tag = "number"

            elif token.type in {
                TokenType.VARIABLE_IDENTIFIER,
                TokenType.FUNCTION_IDENTIFIER,
                TokenType.LOOP_IDENTIFIER,
            }:
                tag = "identifier"

            else:
                tag = None

            if tag:
                self.editor.tag_add(tag, start_index, end_index)

            search_pos = end

    def update_line_numbers(self, event=None):
        """Rewrite the line number column to match the editor's line count."""
        last_line = int(self.editor.index("end-1c").split(".")[0])
        numbers = "\n".join(str(n) for n in range(1, last_line + 1))

        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", numbers, "right")
        self.line_numbers.config(state=tk.DISABLED)
        self.line_numbers.yview_moveto(self.editor.yview()[0])

    def scroll_both(self, *args):
        """Scrollbar callback: scroll the editor and the numbers together."""
        self.editor.yview(*args)
        self.line_numbers.yview(*args)

    def on_editor_scroll(self, first, last):
        """Editor callback: move the scrollbar and keep the numbers aligned."""
        self.editor_scroll_y.set(first, last)
        self.line_numbers.yview_moveto(first)

    # Opens a file dialog to select a LOLCODE source file and loads its content into the editor
    def open_file(self):
        file_path = filedialog.askopenfilename(
            title="Open LOLCODE File",
            filetypes=[
                ("LOLCODE files", "*.lol"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return
        
        self.current_path = Path(file_path)
        
        try:
            with open(self.current_path, "r", encoding="utf-8") as file:
                source_code = file.read()

            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", source_code)
            self.update_line_numbers()
            self.highlight_syntax()
            self.file_label.config(text=self.current_path.name)

        except (OSError, UnicodeError) as error:
            messagebox.showerror(
                "File Error",
                "Could not open the selected file.\n" + str(error)
            )

    def clear_console(self):
        self.console.config(state=tk.NORMAL)
        self.console.delete("1.0", tk.END)
        self.console.config(state=tk.DISABLED)

    def write_to_console(self, text):
        """Append text to the end of the console.

        Args:
            text: The string to display in the console.
        """
        self.console.config(state=tk.NORMAL)
        self.console.insert(tk.END, text + "\n")
        self.console.config(state=tk.DISABLED)

    def submit_input(self):
        """Release the pause in read_from_user once the user submits."""
        self.input_done.set(True)

    def read_from_user(self):
        """Wait for the user to submit text, then return it.
        
        Returns:
            The text the user typed into the input box.
        """

        self.input_done.set(False)

        self.input_entry.focus_set()
        self.root.wait_variable(self.input_done)
        
        text = self.input_var.get()
        
        self.input_var.set("")
        
        return text
    
    def make_table(self, parent, columns, headings, widths):
        table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings"
        )

        for column, heading, width in zip(columns, headings, widths):
            table.heading(column, text=heading)
            table.column(column, width=width, anchor="w")

        table.pack(fill=tk.BOTH, expand=True)
        return table


    def show_parse_tree(self):
        # Parse the editor contents without running the interpreter
        code = self.editor.get("1.0", "end-1c")

        try:
            parser = ParseTreeParser(tokenize(code))
            parser.parse_program()
        except (LexerError, ParserError) as error:
            messagebox.showerror("Parse Tree Error", str(error))
            return

        window = tk.Toplevel(self.root)
        window.title("LOLCODE Parse Tree")
        window.geometry("820x600")
        window.configure(bg="#151525")

        tree_frame = ttk.Frame(window, padding=8)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        tree_text = tk.Text(
            tree_frame,
            wrap="none",
            font=("Consolas", 11),
            background="#10101C",
            foreground="#70F5C4",
            insertbackground="#70F5C4",
            selectbackground="#454263",
            padx=10,
            pady=10,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#454263"
        )

        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree_text.yview)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=tree_text.xview)
        tree_text.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        tree_text.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # Display grammar rules using connecting lines
        lines = []



        def add_tree_lines(node, prefix="", is_last=True, is_root=True):
            if is_root:
                lines.append(node.label)
                next_prefix = ""
            else:
                lines.append(prefix + "|--- " + node.label)
                next_prefix = prefix + ("     " if is_last else "|    ")

            for index, child in enumerate(node.children):
                last_child = index == len(node.children) - 1
                add_tree_lines(child, next_prefix, last_child, False)

        add_tree_lines(parser.parse_tree)

        tree_text.insert(tk.END, "\n".join(lines))
        tree_text.configure(state="disabled")

    def update_symbol_table(self):
        """Refresh the symbol table using the interpreter's current environment."""
        for item in self.symbol_table.get_children():
            self.symbol_table.delete(item)

        variables = self.interpreter.environment.get_variables()

        for name, value in variables.items():
            if value is None:
                display_value = "NOOB"
            elif isinstance(value, bool):
                display_value = "WIN" if value else "FAIL"
            else:
                display_value = value
                
            self.symbol_table.insert(
                "",
                tk.END,
                values=(name, display_value, get_data_type(value).name)
            )

    def run_lexer(self):
        # Get the source code from the editor
        code = self.editor.get("1.0", "end-1c")

        # Clear the existing tables
        for item in self.lexeme_table.get_children():
            self.lexeme_table.delete(item)

        for item in self.symbol_table.get_children():
            self.symbol_table.delete(item)

        try:
            # Tokenize the source code
            tokens = tokenize(code)

            # Syntax analysis, initialize the parser
            parser = Parser(tokens)
            tree = parser.parse_program()

            # Display the tokens in the lexeme table
            for token in tokens:
                self.lexeme_table.insert(
                    "",
                    tk.END,
                    values=(
                        token.lexeme,
                        token.type.name,
                        token.line_num
                    )
                )
                    
            self.run_interpreter(tree)

            self.update_symbol_table()

        except (LexerError, ParserError) as error:
            # Errors found before the program runs: clear the console and show the message
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(tk.END, str(error))
            self.console.config(state=tk.DISABLED)
        except (SemanticError, LolRuntimeError) as error:
            self.write_to_console(str(error))

        except Exception as error:
            # Display unexpected errors
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(
                tk.END,
                "Error: " + str(error)
            )
            self.console.config(state=tk.DISABLED)

    def run_interpreter(self, tree):
        """Executes the program.
        
        Args:
            tree: The parse tree of the program"""
        self.clear_console()

        self.interpreter = Interpreter(self.write_to_console, self.read_from_user, self.update_symbol_table)
        self.interpreter.execute(tree)

if __name__ == "__main__":
    root = tk.Tk()
    app = LOLCODEGUI(root)
    root.mainloop()
