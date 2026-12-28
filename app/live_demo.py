"""One fictional passage. Python 3.10+, installed Codex CLI, existing ChatGPT sign-in.
Run with Start Demo.cmd. No third-party packages, API key, uploads or report editing.
"""
import datetime as dt
import hashlib
import http.server
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser

ROOT = Path(__file__).resolve().parent
MODEL = "gpt-6.2-sol"
EXPECTED = "ce2a2cfdb08ebf07143966c9fb33985f3144ef48e0b7f059b05ff48fd583a097"
SAVED_PROMPT_SHA256 = "402c5f86a3c12d83e260a939d30b7925bee967b48b93f91803d3940178a56d07"
PAGES = {"index.html","Demo.html","Sources.html","Brief.pdf","style.css",
         "assets/cover.jpg","assets/fonts.css","assets/OFL-inter.txt","evidence.json",
         "example/review.txt",
         "example/direct-run.json","example/direct-response.json"}
TYPES = {".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",
         ".pdf":"application/pdf",".json":"application/json",".txt":"text/plain; charset=utf-8",".jpg":"image/jpeg"}
ERROR = "The live run did not finish. Choose the saved replay or the checklist."
FLAGS = subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0

def digest(b):
    return hashlib.sha256(b).hexdigest()

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def fixed_prompt():
    content = (ROOT/"example/review.txt").read_bytes()
    if digest(content)!=EXPECTED:
        raise ValueError("The fixed fictional prompt has changed.")
    return content

def cli_path():
    # Do not resolve executables from the package directory.
    candidates = [Path(folder) for folder in os.get_exec_path() if folder and
                  Path(folder).is_absolute() and Path(folder).resolve() not in (ROOT,Path.cwd().resolve())]
    exe = shutil.which("codex.exe" if os.name=="nt" else "codex",path=os.pathsep.join(map(str,candidates)))
    if exe and Path(exe).is_absolute() and Path(exe).resolve().parent not in (ROOT, Path.cwd().resolve()):
        return exe
    if os.name=="nt":
        ps = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
        r = subprocess.run([str(ps),"-NoProfile","-NonInteractive","-Command",
            "(Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1).InstallLocation"],
            capture_output=True,timeout=12,creationflags=FLAGS)
        loc=r.stdout.decode(errors="replace").strip()
        if loc:
            app=Path(loc)/"app/resources/codex.exe"
            if app.is_absolute() and app.is_file() and app.name=="codex.exe":
                return str(app)
    raise ValueError("Codex CLI unavailable. Use the replay or manual route.")

def preflight():
    if any(os.environ.get(k) for k in ("OPENAI_API_KEY","CODEX_API_KEY","OPENAI_BASE_URL","OPENAI_API_BASE","CODEX_ACCESS_TOKEN")):
        raise ValueError("Custom credentials or endpoint detected. Live mode is off.")
    fixed_prompt()
    exe=cli_path()
    r=subprocess.run([exe,"login","status"],capture_output=True,creationflags=FLAGS,timeout=14)
    lines=(r.stdout+b"\n"+r.stderr).decode("utf8","replace").lower().splitlines()
    if r.returncode or not any(t.strip() in ("logged in using chatgpt","logged in with chatgpt") for t in lines):
        raise ValueError("An existing ChatGPT login in Codex is required. Use replay or paste.")
    return exe

def unique(items):
    obj={}
    for key,value in items:
        if key in obj: raise ValueError()
        obj[key]=value
    return obj

def check(raw, passage):
    if not isinstance(raw,str) or len(raw)>5000: raise ValueError()
    obj=json.loads(raw,object_pairs_hook=unique)
    if isinstance(obj,dict) and len(obj)==1 and obj.get("abstain") is True:
        return {}
    keys={"link_quote","link_limit","alternative_quote","alternative_limit","question"}
    if not isinstance(obj,dict) or obj.keys()!=keys: raise ValueError()
    if not all(isinstance(v,str) and v.strip() and len(v.encode("utf-16-le"))<=960 for v in obj.values()):
        raise ValueError()
    spans={}
    for key in ("link_quote","alternative_quote"):
        v=obj[key]
        a=passage.find(v)
        if len(v)>100 or v!=v.strip() or a<0 or a!=passage.rfind(v): raise ValueError()
        spans[key]=[a,a+len(v)]
    (a,b),(c,d)=spans.values()
    if a<d and c<b: raise ValueError()
    return spans

def generate():
    # No HTTP body, query text, choices, document paths or user-controlled prompt.
    try:
        exe=preflight()
        prompt=fixed_prompt()
        version=subprocess.run([exe,"--version"],capture_output=True,timeout=8,
            creationflags=FLAGS,check=True).stdout.decode("utf8","replace").strip()
    except ValueError as e:
        return {"failure":str(e)}
    except (OSError,subprocess.SubprocessError):
        return {"failure":"Could not verify Codex. Use the replay or manual route."}
    meta={"case":"Grocer-01","requested_model":MODEL,"client":version,
          "started_utc":now(),"prompt_sha256":EXPECTED,"attempts_by_app":1,
          "scope":"Fictional demonstration. No judgment, benchmark score or proof of model identity."}
    try:
        with tempfile.TemporaryDirectory(prefix="fictional-review-") as folder:
            cmd=[exe,"exec","--ephemeral","--ignore-user-config","--web-search","disabled",
                 "--no-read-memories","--no-subagents","--sandbox","read-only",
                 "--skip-git-repo-check","--color","never","--json","-m",MODEL,"-"]
            r=subprocess.run(cmd,cwd=folder,creationflags=FLAGS,capture_output=True,
                             input=prompt,timeout=100,check=False)
        meta["finished_utc"]=now()
        events=[json.loads(line) for line in r.stdout.decode("utf8").splitlines() if line.strip()]
        items=[e["item"] for e in events if e.get("type")=="item.completed"]
        answers=[i["text"] for i in items if i.get("type")=="agent_message"]
        completed=sum(e.get("type")=="turn.completed" for e in events)
        if r.returncode or len(answers)!=1 or completed!=1 or any(i.get("type") not in
                ("agent_message","reasoning","plan") for i in items):
            return {"failure":ERROR,"run":meta}
        raw=answers[0]
        meta["reply_sha256"]=digest(raw.encode("utf8"))
        try:
            meta["spans_zero_based_end_exclusive"]=check(raw,prompt.decode().split("FICTIONAL PASSAGE\n")[1])
        except (ValueError,UnicodeError):
            return {"failure":"Response failed the format or quote check. No assessment was generated.","run":meta}
        return {"reply":raw,"run":meta}
    except subprocess.TimeoutExpired:
        return {"failure":"Codex timed out. No automatic retry. Use the recorded example.","run":meta}
    except (OSError,ValueError,KeyError,TypeError,AttributeError,subprocess.SubprocessError):
        return {"failure":ERROR,"run":meta}

class Local(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send(self,status,data=b"",kind="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","SAMEORIGIN")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.end_headers()
        if data: self.wfile.write(data)

    def route(self):
        if self.headers.get("Host")!=self.server.authority or not self.path.startswith(self.server.prefix):
            return None
        return self.path[len(self.server.prefix):]

    def do_GET(self):
        name=self.route()
        if name not in PAGES: return self.send(404)
        p=ROOT/name
        if not p.is_file() or ROOT not in p.resolve().parents: return self.send(404)
        data=p.read_bytes()
        if name in ("Demo.html","index.html"):
            data=data.replace(b'data-live="no"',b'data-live="yes"').replace(b"connect-src 'none'",b"connect-src 'self'")
        self.send(200,data,TYPES[p.suffix])

    def do_POST(self):
        s=self.server
        if (self.route()!="review" or self.headers.get("Origin")!="http://"+s.authority or
            self.headers.get("X-Fictional-Review")!="Grocer-01" or
            self.headers.get("Content-Length")!="0" or "Transfer-Encoding" in self.headers):
            return self.send(403)
        with s.lock:
            if s.used: return self.send(409)
            s.used=True
        try: result=s.run_once()
        except Exception: result={"failure":ERROR}
        self.send(200,json.dumps(result,ensure_ascii=True).encode(),"application/json")

def server():
    s=http.server.ThreadingHTTPServer(("127.0.0.1",0),Local)
    s.authority="127.0.0.1:"+str(s.server_port)
    s.prefix="/"+secrets.token_urlsafe(24)+"/"
    s.url="http://"+s.authority+s.prefix+"index.html"
    s.used=False
    s.lock=threading.Lock()
    s.run_once=generate
    s.timeout=.5
    return s

def main():
    if sys.argv[1:]==["--check"]:
        try:
            preflight()
            record=json.loads((ROOT/"example/direct-run.json").read_text(encoding="utf8"))
            assert record["run"]["prompt_sha256"]==SAVED_PROMPT_SHA256
            assert record["run"]["reply_sha256"]==digest(record["reply"].encode())
            assert check(record["reply"],fixed_prompt().decode().split("FICTIONAL PASSAGE\n")[1])==record["run"]["spans_zero_based_end_exclusive"]
            assert all((ROOT/n).is_file() for n in PAGES)
        except Exception:
            print("Check failed. Open index.html to use the recorded response.")
            raise SystemExit(1)
        print("PASS: existing ChatGPT sign-in, fixed prompt, recorded reply, files. No model request.")
        return
    with server() as s:
        print("Reviewing Hate Crime Reports with AI | Fictional demo")
        print("Keep this window open. Close it or press Ctrl+C to stop.")
        print("One optional Codex request per launch. Automatic stop after 30 minutes.")
        print("If the browser stays closed, open this local URL:\n"+s.url,flush=True)
        try:
            webbrowser.open_new_tab(s.url)
            end=time.monotonic()+1800
            while time.monotonic()<end:s.handle_request()
        except KeyboardInterrupt:
            pass

if __name__=="__main__": main()
