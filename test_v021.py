import unittest, datetime as dt, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
import recap,presentation
from ui import shorten
class UpdateTests(unittest.TestCase):
 def test_limit(self):
  self.assertEqual(shorten('abcdef',4),'abc…');self.assertEqual(shorten('abcdef',0),'abcdef')
 def test_navigation(self):
  with tempfile.TemporaryDirectory() as d,patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    g=recap.GUI(root);g.rows=[(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc),'abcdefghijk','channel','Channel','Video')];g.year.set('2026');g.change_year();p=presentation.Presentation(g);root.update();p.jump(8);self.assertEqual(p.index,8);self.assertEqual(len(p.dots.winfo_children()),9);self.assertEqual(len(p.cards[-1][2]),6);p.toggle_play();p.tick();self.assertFalse(p.playing);p.jump(0);p.toggle_play();p.tick();self.assertEqual(p.index,1);p.stop();p.close()
   finally:root.destroy()
