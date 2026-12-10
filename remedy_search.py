import re, json, sys, subprocess
import shutil
from pathlib import Path as _P


def find_pdftotext():
    """Find Poppler's pdftotext: on PATH, or next to this script (Windows-friendly)."""
    found = shutil.which("pdftotext")
    if found:
        return found
    here = _P(__file__).resolve().parent
    for cand in [here / "pdftotext.exe", here / "pdftotext", here / "poppler" / "bin" / "pdftotext.exe",
                 here / "poppler" / "Library" / "bin" / "pdftotext.exe"]:
        if cand.exists():
            return str(cand)
    raise SystemExit(
        "pdftotext পাওয়া যায়নি।\n"
        "Windows-এ: Poppler (poppler-windows) ডাউনলোড করে zip খুলুন, "
        "এর bin ফোল্ডার থেকে pdftotext.exe এই remedy-pwa ফোল্ডারে কপি করুন।\n"
        "Poppler for Windows: https://github.com/oschwartz10612/poppler-windows/releases"
    )
from pathlib import Path



def build(PDF, OUT):

    text = subprocess.run([find_pdftotext(), "-layout", PDF, "-"],
                          capture_output=True, text=True, check=True).stdout
    pages = text.split("\f")

    # 1) Disease list from the CONTENTS pages
    contents_lines = []
    in_contents = False
    for p in pages:
        if "CONTENTS" in p and "....." in p:
            in_contents = True
        if in_contents:
            for line in p.splitlines():
                if re.search(r"\.{5,}\s*[ivxlc\d]+\s*$", line.strip()):
                    contents_lines.append(line.strip())
            if not re.search(r"\.{5,}", p):
                in_contents = False
    diseases = []
    for line in contents_lines:
        title = re.sub(r"\s*\.{5,}.*$", "", line).strip()
        if title:
            diseases.append(title)

    def base_key(title):
        return re.sub(r"\s*\(.*?\)", "", title).strip().upper()

    key_map = {}
    for t in diseases:
        key_map.setdefault(base_key(t), t)

    # 2) Walk body pages, detect disease headings, collect remedy lines
    REMEDY_RE = re.compile(r"^([A-Z][A-Za-z\.\-’'\s\(\)]{1,40}?)\s*(\(\w+\))?\s*:\s*(.*)$")
    entries = {}
    current = None
    skip_pages = 0

    def clean(s):
        return re.sub(r"\s+", " ", s).strip()

    for pno, page in enumerate(pages):
        lines = page.splitlines()
        for raw in lines:
            line = raw.rstrip()
            stripped = line.strip()
            if not stripped:
                continue
            # running header like "12   ACNE" or "ACNE—ACNE FACE LOTION   13"
            if re.match(r"^\d+\s+[A-Z]", stripped) or re.search(r"\s\d+$", stripped) and stripped.upper() == stripped and len(stripped) < 80:
                continue
            head = stripped.upper()
            head_base = re.sub(r"\s*\(.*?\)", "", head).strip()
            if line.strip() == stripped and stripped.upper() == stripped and head_base in key_map and len(stripped) < 60:
                current = key_map[head_base]
                entries.setdefault(current, {"name": current, "description": "", "remedies": []})
                continue
            if current is None:
                continue
            m = REMEDY_RE.match(stripped)
            if m and len(m.group(1)) <= 40 and line[: len(line) - len(line.lstrip())] == "" :
                rname = clean(m.group(1))
                freq = (m.group(2) or "").strip("()")
                rest = m.group(3)
                # Keep only the rightmost (indication) column for consistency
                # pdftotext puts the indication after the colon.
                entries[current]["remedies"].append({"remedy": rname, "freq": freq, "text": clean(rest)})
            else:
                # continuation of previous remedy or of description
                if entries[current]["remedies"]:
                    cont = clean(line[31:]) if len(line) > 31 else ""
                    if cont:
                        entries[current]["remedies"][-1]["text"] += " " + cont
                elif len(entries[current]["description"]) < 2000:
                    entries[current]["description"] += " " + clean(stripped)

    out = []
    for t in diseases:
        e = entries.get(t)
        if e and e["remedies"]:
            e["description"] = clean(e["description"])[:1500]
            e["aliases"] = re.findall(r"\(([^)]+)\)", t)
            e["remedies"] = [
                {**r, "text": clean(re.sub(r"(\w)- (\w)", r"\1\2", r["text"]))}
                for r in e["remedies"] if len(r["remedy"]) > 2
            ]
            out.append({**e, "title": t})

    Path(OUT).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("diseases in contents:", len(diseases))
    print("diseases parsed with remedies:", len(out))
    print("total remedy lines:", sum(len(d["remedies"]) for d in out))
    return out

# Local search server: python3 remedy_search.py path/to/FIND_YOUR_REMEDY.pdf
# Then open http://localhost:8765 in your browser.
# ---------------------------------------------------------------------------
import difflib, http.server, urllib.parse

HTML = r"""<!doctype html>
<html lang="bn"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>রেমেডি সার্চ</title>
<style>
:root{--bg:#fbf9f6;--fg:#222;--muted:#6b6b6b;--card:#fff;--line:#e5e0d8;--accent:#7a4f2b}
@media (prefers-color-scheme:dark){:root{--bg:#1b1b1d;--fg:#eee;--muted:#9a9a9a;--card:#242427;--line:#38383d;--accent:#d7a86e}}
*{box-sizing:border-box}
body{margin:0;font-family:"Noto Sans Bengali","Kalpurush",system-ui,sans-serif;background:var(--bg);color:var(--fg);line-height:1.6}
main{max-width:860px;margin:0 auto;padding:24px 16px}
h1{font-size:1.4rem;margin:0 0 4px}
.sub{color:var(--muted);margin:0 0 16px;font-size:.92rem}
input[type=search]{width:100%;padding:12px 14px;font-size:1.05rem;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--fg)}
.hits{margin:14px 0;display:flex;flex-wrap:wrap;gap:8px}
.hit{border:1px solid var(--line);background:var(--card);color:var(--fg);padding:6px 12px;border-radius:999px;cursor:pointer;font-size:.92rem}
.hit:hover{border-color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-top:16px}
.card h2{margin:0 0 6px;font-size:1.2rem;color:var(--accent)}
.desc{color:var(--muted);font-size:.9rem;margin:0 0 12px;max-height:6.5em;overflow:hidden}
table{width:100%;border-collapse:collapse;font-size:.92rem}
td{border-top:1px solid var(--line);padding:8px 6px;vertical-align:top}
td.r{font-weight:600;white-space:nowrap;width:30%}
td.f{color:var(--muted);white-space:nowrap;width:1%;padding-right:12px}
.note{color:var(--muted);font-size:.82rem;margin-top:14px}
.empty{color:var(--muted);margin-top:18px}
</style></head><body><main>
<h1>রোগ অনুযায়ী রেমেডি খুঁজুন</h1>
<p class="sub">রোগের নাম লিখুন (ইংরেজিতে, যেমন: acne, cough, diarrhea)। বইয়ের নাম ও বিকল্প নামেও খোঁজা যাবে।</p>
<input id="q" type="search" placeholder="রোগের নাম লিখুন…" autofocus autocomplete="off">
<div id="hits" class="hits"></div>
<div id="out"></div>
<p class="note">এটি শুধু তথ্য-সহায়তার জন্য। চিকিৎসার আগে যোগ্য চিকিৎসকের পরামর্শ নিন।</p>
</main>
<script>
const q=document.getElementById('q'),hits=document.getElementById('hits'),out=document.getElementById('out');
let t;
q.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(search,150)});
async function search(){
  const v=q.value.trim();
  if(!v){hits.innerHTML='';out.innerHTML='';return}
  const r=await fetch('/api/search?q='+encodeURIComponent(v));
  const data=await r.json();
  hits.innerHTML='';out.innerHTML='';
  if(!data.length){out.innerHTML='<p class="empty">কোনো রোগ পাওয়া যায়নি। অন্য বানানে চেষ্টা করুন।</p>';return}
  data.forEach((d,i)=>{
    const b=document.createElement('button');b.className='hit';b.textContent=d.title;
    b.onclick=()=>show(d.id);hits.appendChild(b);
  });
  if(data.length===1||data[0].score>=0.99) show(data[0].id);
}
async function show(id){
  const r=await fetch('/api/disease?id='+id);const d=await r.json();
  const rows=d.remedies.map(x=>`<tr><td class="r">${esc(x.remedy)}</td><td class="f">${esc(x.freq)}</td><td>${esc(x.text)}</td></tr>`).join('');
  out.innerHTML=`<div class="card"><h2>${esc(d.title)}</h2>
    ${d.description?`<p class="desc">${esc(d.description)}</p>`:''}
    <table>${rows}</table></div>`;
}
function esc(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
</script></body></html>"""


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def search(index, query, limit=10):
    qtoks = norm(query)
    qstr = " ".join(qtoks)
    results = []
    for i, d in enumerate(index):
        names = [d["title"]] + d.get("aliases", [])
        best = 0.0
        for n in names:
            nstr = " ".join(norm(n))
            if not nstr:
                continue
            if nstr == qstr:
                best = max(best, 1.0)
            elif qstr and qstr in nstr:
                best = max(best, 0.9 - 0.002 * len(nstr))
            elif qtoks and all(any(t in w for w in norm(n)) for t in qtoks):
                best = max(best, 0.75)
            else:
                best = max(best, difflib.SequenceMatcher(None, qstr, nstr).ratio() * 0.7)
        if best >= 0.45:
            results.append((best, i))
    results.sort(key=lambda x: -x[0])
    return [{"id": i, "title": index[i]["title"], "score": round(s, 3)} for s, i in results[:limit]]


class Handler(http.server.BaseHTTPRequestHandler):
    index = []

    def _send(self, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        if u.path == "/":
            self._send(HTML, "text/html; charset=utf-8")
        elif u.path == "/api/search":
            self._send(json.dumps(search(self.index, qs.get("q", [""])[0]), ensure_ascii=False))
        elif u.path == "/api/disease":
            i = int(qs.get("id", ["0"])[0])
            self._send(json.dumps(self.index[i], ensure_ascii=False))
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


def serve(index_path, port=8765):
    Handler.index = json.loads(Path(index_path).read_text(encoding="utf-8"))
    print(f"Loaded {len(Handler.index)} diseases. Open http://localhost:{port}")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 remedy_search.py path/to/FIND_YOUR_REMEDY.pdf")
        sys.exit(1)
    pdf_path = sys.argv[1]
    index_file = "remedy_index.json"
    build(pdf_path, index_file)
    serve(index_file)
