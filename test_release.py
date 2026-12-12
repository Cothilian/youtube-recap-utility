import unittest, tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
import recap
class ReleaseTests(unittest.TestCase):
    def test_pending_callbacks_cancelled(self):
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            root=tk.Tk(); gui=recap.GUI(root)
            gui.schedule_refresh(); gui.change_language()
            jobs=[gui.poll_job,gui.refresh_job,gui.language_job]
            root.destroy()
            self.assertTrue(all(getattr(gui,k) is None for k in ('poll_job','refresh_job','language_job')))
            self.assertTrue(all(j not in root.tk.call('after','info') for j in jobs))

    def test_application_icon(self):
        import sys
        with tempfile.TemporaryDirectory() as d, patch.object(recap,'APP',Path(d)):
            root=tk.Tk()
            try:
                gui=recap.GUI(root)
                if sys.platform == 'win32':
                    self.assertTrue(root.iconbitmap())
                else:
                    self.assertGreater(root._app_icon.width(),0)
            finally: root.destroy()
        self.assertIn('--add-data "app.ico;."',Path(__file__).with_name('Build-Windows.bat').read_text())
