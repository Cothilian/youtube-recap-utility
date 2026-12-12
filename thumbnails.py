import re, urllib.request, hashlib, io, os, html
from pathlib import Path
from PIL import Image

def read(url,limit):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=8) as r:
        data=r.read(limit+1)
    if len(data)>limit:raise ValueError('Response too large')
    return data

def fetch(kind,id):
    cache=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'YouTubeRecap'/'thumbnails';cache.mkdir(parents=True,exist_ok=True)
    path=cache/(hashlib.sha256((kind+id).encode()).hexdigest()+'.png')
    if path.exists():
        with Image.open(path) as im:return im.copy()
    if kind=='videos' and re.fullmatch(r'[A-Za-z0-9_-]{11}',id):url=f'https://i.ytimg.com/vi/{id}/hqdefault.jpg'
    else:
        match=re.fullmatch(r'https://(?:www\.)?youtube\.com/channel/(UC[A-Za-z0-9_-]{22})/?',id)
        if not match:return None
        page=read('https://www.youtube.com/channel/'+match[1],4000000).decode('utf-8','replace')
        m=re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"',page)
        if not m:return None
        url=html.unescape(m[1]);from urllib.parse import urlparse
        p=urlparse(url)
        if p.scheme!='https' or p.hostname not in ('yt3.googleusercontent.com','yt3.ggpht.com'):return None
    with Image.open(io.BytesIO(read(url,2000000))) as im:
        im.thumbnail((400,400)); result=im.convert('RGB');result.save(path);return result
