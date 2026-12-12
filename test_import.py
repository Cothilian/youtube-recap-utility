import unittest, tempfile, tkinter as tk, time, json
from pathlib import Path
from unittest.mock import patch
import recap
class ImportTests(unittest.TestCase):
    def test_import_keeps_widgets(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            p=Path(d)/'history.json'; p.write_text(json.dumps([{'title':'Watched Test','titleUrl':'https://www.youtube.com/watch?v=abcdefghijk','time':'2025-01-01T12:00:00Z','subtitles':[{'name':'Channel'}]}]))
            root=tk.Tk()
            try:
                gui=recap.GUI(root); frame=gui.main_frame; combo=gui.language_combo; tree=gui.tree; year=gui.year_combo
                gui.top.set('10'); gui.lang.set('sv')
                for _ in range(2):
                    with patch.object(recap.filedialog,'askopenfilename',return_value=str(p)): gui.open()
                    deadline=time.monotonic()+5
                    while gui.busy and time.monotonic()<deadline: root.update(); time.sleep(.01)
                    self.assertFalse(gui.busy); self.assertEqual(len(gui.rows),1); self.assertEqual(gui.year.get(),'2025'); self.assertEqual(gui.top.get(),'10'); self.assertEqual(gui.lang.get(),'sv')
                    for old,new in [(frame,gui.main_frame),(combo,gui.language_combo),(tree,gui.tree),(year,gui.year_combo)]: self.assertIs(old,new)
            finally: root.destroy()
