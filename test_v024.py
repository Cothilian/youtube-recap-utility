import unittest, tkinter as tk, tempfile, datetime as dt
from pathlib import Path
from unittest.mock import patch
import recap, presentation
class NavigationTests(unittest.TestCase):
 def test_navigation_and_frames(self):
  with tempfile.TemporaryDirectory() as d,patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    g=recap.GUI(root);g.rows=[(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc),'a','b','c','d')];g.year.set('2026');g.change_year();p=presentation.Presentation(g);root.update()
    self.assertEqual(p.prevbtn.master,p.dots.master);self.assertEqual(p.nextbtn.master,p.dots.master)
    self.assertEqual([int(w.grid_info()['column']) for w in (p.prevbtn,p.dots,p.nextbtn)],[0,1,2])
    self.assertTrue(p.prevbtn.instate(['disabled']));p.nextbtn.invoke();self.assertEqual(p.index,1);p.prevbtn.invoke();self.assertEqual(p.index,0)
    for frame in (*p.controls,p.nav,p.navrow,p.dots):
     self.assertEqual(int(frame.cget('highlightthickness')),0);self.assertEqual(int(frame.cget('borderwidth')),0)
    p.close()
   finally:root.destroy()
