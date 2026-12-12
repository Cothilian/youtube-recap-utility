import unittest, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
from tkinter import ttk
import recap

class StartupTableTests(unittest.TestCase):
    def test_native_table_visible_on_first_layout(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            root=tk.Tk(); root.withdraw()
            try:
                gui=recap.GUI(root); root.update_idletasks(); root.deiconify(); root.update_idletasks()
                self.assertTrue(gui.tree.winfo_ismapped())
                self.assertGreater(gui.tree.winfo_width(),100)
                self.assertIsInstance(gui.tree.master,ttk.Frame)
                self.assertNotIsInstance(gui.tree.master.master,tk.Canvas)
                self.assertNotIn('Flat.Treeheading',str(ttk.Style(root).layout('Treeview.Heading')))
                self.assertEqual(ttk.Style(root).layout('Treeview')[0][0],'Treeview.field')
                self.assertFalse(gui.table_scroll.winfo_manager())
            finally: root.destroy()
