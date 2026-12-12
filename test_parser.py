import unittest, tempfile, json
from pathlib import Path
from zoneinfo import ZoneInfo
from recap import load, clean_title, video_id, is_ad_entry
class ParserTests(unittest.TestCase):
    def test_titles(self):
        for prefix in ('Watched ', 'Tittade på ', 'Angesehen: ', 'Bekeken: ', 'A regardé ', 'Has visto ', '視聴済み: '):
            self.assertEqual(clean_title(prefix+'Music: SID'),('Music: SID',True))
        self.assertEqual(clean_title('Music: SID angesehen'),('Music: SID',True))
        self.assertEqual(clean_title('Unknown: SID'),('Unknown: SID',False))
    def test_import(self):
        base={'titleUrl':'https://www.youtube.com/watch?v=abcdefghijk','time':'2026-01-01T12:00:00Z'}
        rows=[dict(base,title='Tittade på Music: SID'),dict(base,title='Tittade på Ad',details=[{'name':'Från en annons på Google'}]),dict(base,title='Unknown activity'),dict(base,title='Visade Music'),dict(base,title='Watched Bad',time='bad')]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'history.json'; p.write_text(json.dumps(rows))
            r,s=load(p,ZoneInfo('UTC')); self.assertEqual(len(r),1); self.assertEqual(s['ads'],1); self.assertEqual(s['ambiguous'],1)
            r,s=load(p,ZoneInfo('UTC'),True,True); self.assertEqual(len(r),3)
    def test_urls(self):
        for url in ('https://youtu.be/abcdefghijk','https://youtube.com/shorts/abcdefghijk','https://youtube.com/live/abcdefghijk'):
            self.assertEqual(video_id(url),'abcdefghijk')
        self.assertIsNone(video_id('https://youtube.com.example.org/watch?v=abcdefghijk'))
if __name__=='__main__': unittest.main()
