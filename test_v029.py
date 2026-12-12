import unittest
import presentation
from PIL import Image

class ConsistentCards(unittest.TestCase):
    def test_equal_card_dimensions(self):
        L=presentation.labels('en')
        for key in ('intro','favorite','topviews','videos','month','weekday','streak','unique','summary'):
            rows=[('January','100','')] if key=='month' else [('Example','100','')]
            im=presentation.render((key,'Example',rows,''),'2026','dark',L)
            self.assertEqual(im.size,(1080,640))
            self.assertEqual(im.getpixel((0,0))[3],0)
