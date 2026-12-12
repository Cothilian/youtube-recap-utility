import unittest, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
from tkinter import ttk
import recap, presentation, ui
class PolishTests(unittest.TestCase):
 def test_translations(self):
  for lang in ui.TIP_TEXT:
   self.assertEqual(len(ui.TIP_TEXT[lang].split('|')),len(ui.TIP_KEYS))
   for key in ui.TIP_KEYS: self.assertTrue(ui.describe(lang,key))
 def test_styles_and_scroll(self):
  with tempfile.TemporaryDirectory() as d,patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    g=recap.GUI(root);root.update();s=ttk.Style(root)
    for key in ('TButton','Treeview.Heading','TRadiobutton','TCombobox'):
     self.assertEqual(s.lookup(key,'background',('active',)),'#555555')
    self.assertFalse(hasattr(g,'search'))
    p=presentation.Presentation(g);root.update();p.draw();root.update();self.assertFalse(p.scroll.winfo_manager());p.switch('slide');root.update();p.draw();self.assertFalse(p.scroll.winfo_manager());p.close()
   finally:root.destroy()
