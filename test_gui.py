import unittest, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
from tkinter import ttk
import recap

class SelectionTests(unittest.TestCase):
    def test_independent_dropdowns(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            root=tk.Tk()
            try:
                gui=recap.GUI(root)
                gui.rows=[(recap.dt.datetime(2025,1,1,tzinfo=recap.dt.timezone.utc),'abcdefghijk','channel','Channel','Video')]
                gui.build(); root.update()
                def descendants(w):
                    for c in w.winfo_children():
                        yield c
                        yield from descendants(c)
                expected={}
                for name,value in [('year','2025'),('top','10'),('kind','videos'),('lang','sv'),('top','5')]:
                    var=getattr(gui,name)
                    combo=next(c for c in descendants(root) if isinstance(c,ttk.Combobox) and str(c.cget('textvariable'))==str(var))
                    self.assertFalse(int(combo.cget('exportselection')))
                    combo.focus_set(); combo.current(list(combo.cget('values')).index(value)); combo.event_generate('<<ComboboxSelected>>'); root.update()
                    expected[name]=value
                    for key,val in expected.items(): self.assertEqual(getattr(gui,key).get(),val,key)
                    self.assertEqual(gui.start.get(),'2025-01-01'); self.assertEqual(gui.end.get(),'2025-12-31')
            finally: root.destroy()
if __name__=='__main__': unittest.main()
