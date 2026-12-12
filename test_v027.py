import unittest
import tkinter as tk
from tkinter import ttk
from ui import style_dark

class TableStyleTests(unittest.TestCase):
    def test_single_table_border(self):
        root=tk.Tk()
        try:
            style_dark(root)
            s=ttk.Style(root)
            tree=ttk.Treeview(root,columns=('name','views'),show='headings')
            tree.heading('name',text='Channels'); tree.heading('views',text='Views')
            tree.insert('', 'end',values=('Example',5)); tree.pack(); root.update()
            self.assertEqual(s.layout('Treeview')[0][0],'Treeview.field')
            self.assertEqual(int(s.lookup('Treeview.Heading','borderwidth')),0)
            self.assertNotIn('Flat.Treeheading',str(s.layout('Treeview.Heading')))
            self.assertEqual(s.lookup('Treeview.Heading','background'),'#383838')
            self.assertEqual(s.lookup('Treeview','background'),'#252525')
            self.assertEqual(tree.identify_region(30,12),'heading')
            self.assertEqual(tree.item(tree.get_children()[0],'values'),('Example','5'))
        finally: root.destroy()
