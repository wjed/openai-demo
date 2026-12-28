"""Build the static GitHub Pages edition from the checked local demo. Standard library only."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import base64
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
APP, WEB, OUT = ROOT / 'Interview', ROOT / 'web', ROOT / 'docs'
GITHUB = 'https://github.com/wjed/openai-demo'
TITLE = 'Reviewing Hate Crime Reports with AI'
FILES = ('Brief.pdf', 'assets/cover.jpg', 'assets/fonts.css', 'assets/OFL-inter.txt',
         'evidence.json', 'example/prompt.txt', 'example/provenance.json',
         'example/response.json', 'example/direct-response.json', 'example/direct-run.json')

def read(path):
    return path.read_text(encoding='utf-8')

def splice(text, start, end, value):
    a = text.index(start)
    b = text.index(end, a)
    return text[:a] + value + text[b:]

def build():
    files = {f: (APP/f).read_bytes() for f in FILES}
    files['.nojekyll'] = b''
    files['style.css'] = (read(APP/'style.css') + '\n' + read(WEB/'pages.css')).encode()
    for filename in ['index.html','Demo.html','Presenter.html','Sources.html']:
        s = read(APP/('Presenter.html' if filename == 'index.html' else filename))
        if filename == 'index.html':
            s = s.replace('class="present"', 'class="home"').replace('Presenter | ', '')
            s = splice(s, '<div class="cover">', '</main>', read(WEB/'home.html'))
        elif filename == 'Demo.html':
            s = splice(s, 'const online=', 'let entry=', '')
            s = s.replace('requested=false, ', '')
            s = splice(s, ' const live=online?', ' draw(2,', '')
            s = s.replace("'+live+'", '').replace("'+(online?'':'primary')+'", 'primary')
            s = splice(s, " if(online)$('run')", 'function parse(s){', '}\n')
            s = s.replace('Recorded Codex output · Offline replay','Recorded Codex output · Replay')
            s = s.replace('Page 3 shows this recorded Codex response. Replay it offline or use the checklist.',
                          'Replay the saved Codex response from page 3 or use the checklist. This page makes no model calls.')
            s = s.replace('Copy the fixed prompt into a new chat.', 'Use only the fictional prompt. Never paste real reports or personal information. Copy the fixed prompt into a new chat.')
            s = s.replace('The model never sees this choice.', 'The prompt excludes this choice.')
        elif filename == 'Presenter.html':
            s = s.replace('Offline walkthrough','Presenter guide')
            s = s.replace('For a fresh Codex response, open <b>Start Demo.cmd</b> in this folder. This page offers the offline replay.',
                          'This walkthrough uses a recorded Codex response. You can also use the checklist or paste a response from a separate chat.')
            s = re.sub(r'<(?:p|span) class="[^"]*online-copy[^"]*">.*?</(?:p|span)>', '', s)
            s = splice(s, '<li><span><b>Live on this Windows computer.', '<li><span><b>Manual fallback.',
                '<li><span><b>In your browser.</b> Choose <b>Try the demo</b>, make a first call and select <b>Replay recorded response</b>. This is the output on <a href="Brief.pdf#page=3" target="_blank" rel="noopener">page 3</a>. The checklist works without any AI response.</span></li>\n'
                '<li><span><b>On your own Windows computer.</b> The <a href="'+GITHUB+'#running-locally" target="_blank" rel="noopener noreferrer">local version</a> supports a fresh request using a signed-in Codex CLI. GitHub Pages has no live connection.</span></li>\n')
            s = s.replace('Reset doesn’t cancel a sent request, restore the one-run allowance, delete downloads or clear external history. A new launch enables a new request.', 'A reset leaves downloaded files and separate chat history intact.')
            s = s.replace('This launcher requests', 'The Windows launcher requests')
        else:
            s = s.replace('The brief and replay work offline. A live request, a separate chat and external references require internet access.',
                          'This site replays a saved response. The <a href="'+GITHUB+'#running-locally">Windows version</a> supports a separate live request.')
            s = s.replace('on this computer.', 'on the development computer.')
            s = splice(s, '<p><b>Independent local recomputation.', '</p>',
                       '<p><b>Reproduced counts.</b> The <a href="evidence.json">audit extract</a> includes family lengths, baseline counts, illustrative intervals and hashes of the original inputs. The raw case set and private working materials are outside this public repository.')
        s = s.replace(' data-live="no"', '')
        s = splice(s, '<nav aria-label="Project">', '</nav>', '<nav aria-label="Project">' +
                   ''.join('<a href="'+url+'"'+(' aria-current="page"' if filename==url else '')+'>'+label+'</a>'
                       for url,label in [('index.html','Overview'),('Demo.html','Demo'),('Presenter.html','Presenter'),('Sources.html','Evidence')]))
        s = s.replace('<title>', '<meta name="referrer" content="no-referrer">\n<meta name="description" content="A fictional hate crime reporting exercise by Will Jedrzejczak. Compare two explanations and review a recorded AI response.">\n<title>')
        if filename!='Demo.html':
            s = s.replace('</main>', '</main><footer class="wrap sitefoot"><span>Will Jedrzejczak</span><a href="'+GITHUB+'" target="_blank" rel="noopener noreferrer">Project on GitHub ↗</a></footer>')
        if filename=='index.html':
            s=s.replace('<a href="'+GITHUB+'" target="_blank" rel="noopener noreferrer">View on GitHub ↗</a>','<a href="Presenter.html">Walk through the demo</a>')
        blocks = re.findall('<script>(.*?)</script>',s,re.S)
        hashes = ' '.join("'sha256-"+base64.b64encode(hashlib.sha256(b.encode()).digest()).decode()+"'" for b in blocks)
        s = s.replace("script-src 'unsafe-inline'", "script-src "+(hashes or "'none'"))
        if any(t in s for t in ('fetch(', '127.0.0.1', 'Start Demo.cmd', 'X-Fictional-Review', 'id="run"', 'data-live=')):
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
    assert hashlib.sha256(files['example/prompt.txt']).hexdigest()==meta['run']['prompt_sha256']
    assert hashlib.sha256(meta['reply'].encode()).hexdigest()==meta['run']['reply_sha256']
    script=files['Demo.html'].decode().partition('<script>')[2]
    decoder=json.JSONDecoder()
    for key,value in [('promptText',files['example/prompt.txt'].decode()),('recorded',meta['reply'])]:
        assert decoder.raw_decode(script.partition(key+'=')[2])[0]==value
    passage=json.loads(files['example/provenance.json'])['passage']
    for k,(a,b) in meta['run']['spans_zero_based_end_exclusive'].items():
        assert passage[a:b]==json.loads(meta['reply'])[k]

if __name__=='__main__':
    files=build()
    check(files)
    if '--check' not in sys.argv:
        for f,b in files.items():
            dest=OUT/f
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(b)
    assert {p.relative_to(OUT).as_posix():p.read_bytes() for p in OUT.rglob('*') if p.is_file()}==files
    print('Verified static site, local links, prompt, replay and quote locations.')
