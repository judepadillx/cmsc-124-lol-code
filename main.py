"""
GUI Main File
Utilizes tkinter to create GUI"""

# Imports
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from src.lexer import tokenize
from src.errors import LexerError, ParserError, UnsupportedFileError
from src.gui_helper import build_symbol_rows
from src.parser import Parser



class LOLCODEGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCODE Interpreter - Lexical Analyzer")
        self.root.geometry("1200x760")
        self.current_path = None

        self.build_layout()

    def build_layout(self):
        # Main area: editor on the left, tables on the right
        main = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        main.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        left_panel = ttk.Frame(main, padding=6)
        right_panel = ttk.Frame(main, padding=6)
        main.add(left_panel, weight=3)
        main.add(right_panel, weight=4)

        # File bar
        file_bar = ttk.Frame(left_panel)
        file_bar.pack(fill=tk.X, pady=(0, 6))

        self.file_label = ttk.Label(file_bar, text="No file selected", anchor="w")
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(file_bar, text="Browse…", command=self.open_file).pack(side=tk.RIGHT)

        # Editable source editor w/ a vertical scrollbar
        editor_frame = ttk.LabelFrame(left_panel, text="Code Editor", padding=5)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        self.editor = tk.Text(editor_frame, wrap=tk.NONE, undo=True, font=("Consolas", 11))
        editor_scroll_y = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL, command=self.editor.yview)
        editor_scroll_x = ttk.Scrollbar(editor_frame, orient=tk.HORIZONTAL, command=self.editor.xview)
        self.editor.configure(yscrollcommand=editor_scroll_y.set, xscrollcommand=editor_scroll_x.set)

        self.editor.grid(row=0, column=0, sticky="nsew")
        editor_scroll_y.grid(row=0, column=1, sticky="ns")
        editor_scroll_x.grid(row=1, column=0, sticky="ew")
        editor_frame.rowconfigure(0, weight=1)
        editor_frame.columnconfigure(0, weight=1)

        # Run button
        run_bar = ttk.Frame(left_panel)
        run_bar.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(run_bar, text="Run / Tokenize", command=self.run_lexer).pack(side=tk.LEFT)
        ttk.Button(run_bar, text="Clear Console", command=self.clear_console).pack(side=tk.LEFT, padx=(8, 0))

        # Lexeme table
        lexeme_frame = ttk.LabelFrame(right_panel, text="List of Tokens / Lexemes", padding=5)
        lexeme_frame.pack(fill=tk.BOTH, expand=True)

        self.lexeme_table = self.make_table(
            lexeme_frame,
            columns=("lexeme", "classification", "line"),
            headings=("Lexeme", "Classification", "Line"),
            widths=(180, 220, 55),
        )

        # Symbol table
        symbol_frame = ttk.LabelFrame(right_panel, text="Symbol Table (declarations detected)", padding=5)
        symbol_frame.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        self.symbol_table = self.make_table(
            symbol_frame,
            columns=("variable", "value", "classification"),
            headings=("Variable", "Initial Value", "Value Token Type"),
            widths=(150, 150, 170),
        )

        # Console and future input field at the bottom
        bottom = ttk.LabelFrame(self.root, text="Console / Program I/O", padding=6)
        bottom.pack(fill=tk.X, padx=8, pady=(0, 8))

        self.console = tk.Text(bottom, height=7, wrap=tk.WORD, state=tk.DISABLED, font=("Consolas", 10))
        console_scroll = ttk.Scrollbar(bottom, orient=tk.VERTICAL, command=self.console.yview)
        self.console.configure(yscrollcommand=console_scroll.set)
        self.console.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        console_scroll.pack(side=tk.RIGHT, fill=tk.Y)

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
            parser.parse_program()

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

            # Display a success message in the console
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(
                tk.END,
                "Tokenization successful!\n"
                + str(len(tokens))
                + " tokens found."
            )
            self.console.config(state=tk.DISABLED)

            # Display the detected variable declarations
            symbol_rows = build_symbol_rows(tokens)

            for variable, value, value_type in symbol_rows:
                self.symbol_table.insert(
                    "",
                    tk.END,
                    values=(variable, value, value_type)
                )

            # Display a success message in the console
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(
                tk.END,
                "Tokenization successful!\n"
                + str(len(tokens))
                + " tokens found."
            )
            self.console.config(state=tk.DISABLED)

        except LexerError as error:
            # Display the lexer error in the console
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(tk.END, str(error))
            self.console.config(state=tk.DISABLED)
        except ParserError as error:
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(tk.END, str(error))
            self.console.config(state=tk.DISABLED)
        except Exception as error:
            # Display unexpected errors
            self.console.config(state=tk.NORMAL)
            self.console.delete("1.0", tk.END)
            self.console.insert(
                tk.END,
                "Error: " + str(error)
            )
            self.console.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = LOLCODEGUI(root)
    root.mainloop()