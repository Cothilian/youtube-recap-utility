import unittest, tkinter as tk, tempfile, datetime as dt
from pathlib import Path
from unittest.mock import patch
import recap, presentation
class ReleaseTests(unittest.TestCase):
 def test_table_and_opening(self):
  with tempfile.TemporaryDirectory() as d,patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    g=recap.GUI(root);g.rows=[(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc),str(i),str(i),str(i),str(i)) for i in range(20)];g.year.set('2026');g.change_year();root.update();self.assertFalse(g.table_scroll.winfo_manager());g.top.set('10');g.refresh();root.update();self.assertTrue(g.table_scroll.winfo_manager());g.top.set('5');g.refresh();root.update();self.assertFalse(g.table_scroll.winfo_manager())
    p=presentation.Presentation(g);root.update();self.assertEqual(p.mode,'slide');self.assertEqual(p.index,0);self.assertEqual(len(p.images()),1);self.assertEqual(len(p.images(True)),9);self.assertEqual(p.cards[0][1],'Your YouTube Recap');self.assertEqual(p.cards[1][1],'Favorite Channel');self.assertEqual(p.cards[-1][1],'Overview');p.close()
   finally:root.destroy()
