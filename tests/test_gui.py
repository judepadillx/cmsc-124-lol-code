
"""Basic tests for the LOLCODE GUI."""

import unittest
import tkinter as tk
from unittest.mock import patch

from main import LOLCODEGUI


class TestLOLCODEGUI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            cls.root = tk.Tk()
            cls.root.withdraw()
        except tk.TclError:
            raise unittest.SkipTest(
                "GUI tests require a graphical display."
            )

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "root"):
            cls.root.destroy()

    def setUp(self):
        self.app = LOLCODEGUI(self.root)

    def tearDown(self):
        self.app.root.destroy()
        type(self).root = tk.Tk()
        type(self).root.withdraw()

    def test_gui_creates_tables(self):
        self.assertIsInstance(self.app.lexeme_table, tk.Widget)
        self.assertIsInstance(self.app.symbol_table, tk.Widget)

    def test_symbol_table_has_three_columns(self):
        self.assertEqual(
            self.app.symbol_table["columns"],
            ("variable", "value", "classification")
        )

    def test_run_lexer_displays_tokens_and_declarations(self):
        source = """HAI
        WAZZUP
        I HAS A age ITZ 20
        BUHBYE
        VISIBLE age
        KTHXBYE"""

        self.app.editor.insert("1.0", source)
        self.app.run_lexer()
        print(self.app.console.get("1.0", "end-1c"))

        self.assertGreater(
            len(self.app.lexeme_table.get_children()),
            0
        )

        rows = [
            self.app.symbol_table.item(item, "values")
            for item in self.app.symbol_table.get_children()
        ]

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "age")
        self.assertEqual(rows[0][1], "20")
        self.assertEqual(rows[0][2], "NUMBR_LITERAL")

    def test_run_lexer_displays_uninitialized_variable(self):
        source = """HAI
        WAZZUP
        I HAS A age
        BUHBYE
        KTHXBYE"""

        self.app.editor.insert("1.0", source)
        self.app.run_lexer()
        print(self.app.console.get("1.0", "end-1c"))

        rows = [
            self.app.symbol_table.item(item, "values")
            for item in self.app.symbol_table.get_children()
        ]

        self.assertEqual(
            rows,
            [("age", "(not initialized)", "")]
        )

    def test_run_lexer_displays_parser_error(self):
        self.app.editor.insert("1.0", "HAI\nKTHXBYE extra")
        self.app.run_lexer()
        print(self.app.console.get("1.0", "end-1c"))

        console_text = self.app.console.get("1.0", "end-1c")
        self.assertIn("Error", console_text)


if __name__ == "__main__":
    unittest.main()
