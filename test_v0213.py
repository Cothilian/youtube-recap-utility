import unittest, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
import recap

class TableHeightTests(unittest.TestCase):
    def test_five_rows_even_when_window_grows(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            root=tk.Tk()
            try:
                gui=recap.GUI(root)
                for i in range(5): gui.tree.insert('', 'end', values=(str(i),1))
                root.update()
                height=gui.tree.winfo_height()
                self.assertEqual(int(gui.tree.cget('height')),5)
                self.assertTrue(gui.tree.bbox(gui.tree.get_children()[-1]))
                self.assertFalse(gui.table_scroll.winfo_manager())
                root.geometry('800x600'); root.update()
                self.assertEqual(gui.tree.winfo_height(),height)
                for i in range(5): gui.tree.insert('', 'end', values=(str(i),1))
                root.update()
                self.assertTrue(gui.table_scroll.winfo_manager())
            finally: root.destroy()
