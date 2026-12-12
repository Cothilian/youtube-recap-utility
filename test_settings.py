import unittest, tempfile, tkinter as tk, json
from pathlib import Path
from unittest.mock import patch
from tkinter import ttk
import recap
class SettingsTests(unittest.TestCase):
    def test_language_restart(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            for lang in recap.STRINGS:
                root=tk.Tk(); gui=recap.GUI(root)
                def descendants(w):
                    for c in w.winfo_children():
                        yield c
                        yield from descendants(c)
                combo=next(c for c in descendants(root) if isinstance(c,ttk.Combobox) and str(c.cget('textvariable'))==str(gui.lang))
                combo.current(list(combo.cget('values')).index(lang)); combo.event_generate('<<ComboboxSelected>>'); root.update()
                self.assertIs(gui.language_combo,combo)
                self.assertEqual(gui.language_combo.get(),lang)
                self.assertEqual(gui.language_combo.current(),list(recap.STRINGS).index(lang))
                self.assertEqual(json.loads(gui.settings.read_text())['lang'],lang)
                root.destroy()
                root=tk.Tk(); gui=recap.GUI(root)
                self.assertEqual(gui.lang.get(),lang)
                self.assertEqual(gui.language_combo.get(),lang)
                gui.close()
if __name__=='__main__': unittest.main()
