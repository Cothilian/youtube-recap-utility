import unittest, tempfile, tkinter as tk, datetime as dt
from pathlib import Path
from unittest.mock import patch
import recap, presentation
class RecapTests(unittest.TestCase):
 def test_cards(self):
  with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
   root=tk.Tk()
   try:
    gui=recap.GUI(root); gui.rows=[(dt.datetime(2026,1,1,tzinfo=dt.timezone.utc),'abcdefghijk','channel','Channel','Video')]; gui.year.set('2026');gui.change_year(); p=presentation.Presentation(gui);root.update();self.assertEqual(len(p.images()),1);self.assertEqual(p.cards[1][2][0][1],'1');p.hidden={'intro'};p.switch('slide');self.assertEqual(len(p.images()),1);self.assertEqual(len(p.images(True)),8);p.move(1);p.fullscreen(True);p.fullscreen(False);root.update();p.win.destroy()
   finally:root.destroy()
if __name__=='__main__':unittest.main()
