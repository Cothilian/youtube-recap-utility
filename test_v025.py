import unittest, tkinter as tk, tempfile, datetime as dt, time
from pathlib import Path
from unittest.mock import patch
import recap, presentation
class PolishTests(unittest.TestCase):
 def test_rounding_and_viewport(self):
  with tempfile.TemporaryDirectory() as d,patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    g=recap.GUI(root);g.rows=[(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc),'a','b','c','d')];g.year.set('2026');g.change_year();p=presentation.Presentation(g);root.update();time.sleep(.12);root.update()
    self.assertFalse(p.can_scroll);self.assertEqual(p.canvas.yview(),(0.,1.));self.assertFalse(p.scroll.winfo_manager());self.assertEqual(p.images()[0].getpixel((0,0))[3],0);self.assertEqual(p.images()[0].getpixel((100,100))[3],255)
    self.assertIn('Rounded.Button.border',str(tk.ttk.Style(root).layout('TButton')))
    p.jump(8);root.update();time.sleep(.12);root.update();self.assertFalse(p.can_scroll);self.assertEqual(p.images()[0].height,640);p.jump(0);root.update();time.sleep(.12);root.update();self.assertFalse(p.can_scroll);self.assertEqual(p.canvas.yview(),(0.,1.));p.close()
   finally:root.destroy()
