"""Generate and verify the public static site and the optional local download."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import base64
import hashlib
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
APP, OUT = ROOT / 'app', ROOT / 'docs'
PACKAGE = ROOT / 'output' / 'Reporting-Review.zip'
SHARED = ('Brief.pdf','assets/cover.jpg','assets/fonts.css','assets/OFL-inter.txt',
          'evidence.json','example/review.txt','example/direct-response.json',
          'example/direct-run.json','style.css')
HTML = ('index.html','Demo.html','Sources.html')
LOCAL = ('Start Demo.cmd','live_demo.py')
RECORDED_PROMPT = '402c5f86a3c12d83e260a939d30b7925bee967b48b93f91803d3940178a56d07'

def splice(text, start, end, value):
    a = text.index(start)
    b = text.index(end, a)
    return text[:a] + value + text[b:]

def build():
    files = {f: (APP/f).read_bytes() for f in SHARED}
    files['.nojekyll'] = b''
    for filename in HTML:
        s = (APP/filename).read_text(encoding='utf-8').replace(' data-live="no"', '')
        if filename == 'Demo.html':
            s = splice(s, 'const online=', 'let entry=', '')
            s = s.replace('requested=false, ', '')
            s = splice(s, ' const live=online?', ' draw(2,', '')
            s = s.replace("'+live+'", '').replace("'+(online?'':'primary')+'", 'primary')
            s = splice(s, " if(online)$('run')", 'function parse(s){', '}\n')
            s = s.replace('Review one recorded Codex response to this fictional case, or use the checklist on your own.',
                          'Explore a recorded Codex response or use the checklist on your own. This page makes no model calls.')
            blocks = re.findall('<script>(.*?)</script>',s,re.S)
            hashes = ' '.join("'sha256-"+base64.b64encode(hashlib.sha256(b.encode()).digest()).decode()+"'" for b in blocks)
            s = s.replace("script-src 'unsafe-inline'", "script-src "+(hashes or "'none'"))
        if any(t in s for t in ('fetch(', '127.0.0.1', 'Start Demo.cmd', 'X-Fictional-Review', 'id="run"', 'data-live=', 'unsafe-inline')):
            raise ValueError('Unexpected local integration on '+filename)
        files[filename] = s.encode()
    return files

class Links(HTMLParser):
    def __init__(self,html):
        super().__init__()
        self.targets, self.ids = [], set()
        self.feed(html)
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href'): self.targets.append(v)
            if k=='id': self.ids.add(v)

def check(files):
    pages = {f:Links(b.decode()) for f,b in files.items() if f.endswith('.html')}
    for f,p in pages.items():
        for ref in p.targets+re.findall(r'href="([^"]+)"',files[f].decode().partition('<script>')[2]):
            url=urlsplit(ref)
            if url.scheme=='https': continue
            assert not url.scheme and not url.netloc
            local=url.path or f
            assert local in files, (f,ref)
            if url.fragment and local in pages: assert url.fragment in pages[local].ids,(f,ref)
    meta=json.loads(files['example/direct-run.json'])
    assert meta['reply']==files['example/direct-response.json'].decode()
    assert meta['run']['prompt_sha256']==RECORDED_PROMPT
    assert hashlib.sha256(meta['reply'].encode()).hexdigest()==meta['run']['reply_sha256']
    script=files['Demo.html'].decode().partition('<script>')[2]
    decoder=json.JSONDecoder()
    prompt=files['example/review.txt'].decode()
    passage=prompt.split('FICTIONAL PASSAGE\n')[1]
    for key,value in [('promptText',prompt),('recorded',meta['reply']),('passage',passage),('savedRun',meta['run'])]:
        assert decoder.raw_decode(script.partition(key+'=')[2])[0]==value
    for k,(a,b) in meta['run']['spans_zero_based_end_exclusive'].items():
        assert passage[a:b]==json.loads(meta['reply'])[k]

if __name__=='__main__':
    files=build()
    check(files)
    local={n:(APP/n).read_bytes() for n in HTML+SHARED+LOCAL}
    if '--check' not in sys.argv:
        for f,b in files.items():
            dest=OUT/f
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(b)
        PACKAGE.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(PACKAGE,'w') as z:
            for n,b in sorted(local.items()):
                z.writestr(zipfile.ZipInfo(n), b, compress_type=zipfile.ZIP_DEFLATED)
    assert {p.relative_to(OUT).as_posix():p.read_bytes() for p in OUT.rglob('*') if p.is_file()}==files
    with zipfile.ZipFile(PACKAGE) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(local)
        assert all(z.read(n)==b for n,b in local.items())
    print('Verified static site, local links, review template, replay, quote locations and package.')
