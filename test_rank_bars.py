import unittest
import presentation as p

class RankBars(unittest.TestCase):
    def test_proportions_and_gap(self):
        rows=[('First','1,000','channel1'),('Second','500','channel2')]
        im=p.render(('topviews','Top 5 Channels',rows,''),'2026','dark',p.labels('en'))
        accent=(255,119,119)
        # Interior of the bars, excluding the outlined track.
        y=169+45
        widths=[sum(im.getpixel((x,y+i*79))[:3]==accent for x in range(196,900)) for i in range(2)]
        self.assertGreater(widths[0],0)
        self.assertAlmostEqual(widths[1]/widths[0],.5,delta=.03)
        self.assertNotEqual(im.getpixel((950,y))[:3],accent)
    def test_summary_placeholder_gap(self):
        rows=[('Channel','100','channel'),('Video','50','abcdefghijk')]
        im=p.render(('summary','Overview',rows,''),'2026','dark',p.labels('en'))
        self.assertTrue(all(im.getpixel((x,250))[:3]==(32,33,36) for x in range(181,196)))
