import unittest
import tkinter as tk
from tkinter import ttk
from ui import style_dark

class ButtonRenderingTests(unittest.TestCase):
    def test_button_layout_and_command(self):
        root=tk.Tk()
        try:
            style_dark(root)
            calls=[]
            button=ttk.Button(root,text='Import JSON',command=lambda:calls.append(True))
            button.pack(padx=20,pady=20)
            root.update()
            layout=ttk.Style(root).layout('TButton')
            self.assertEqual([name for name,_ in layout],['Rounded.Button.border','Button.padding'])
            self.assertEqual(button.identify(button.winfo_width()//2,button.winfo_height()//2),'label')
            self.assertEqual(button.cget('text'),'Import JSON')
            button.invoke(); self.assertEqual(calls,[True])
            button.state(['disabled']); button.invoke(); self.assertEqual(calls,[True])
        finally:
            root.destroy()
