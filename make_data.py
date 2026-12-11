"""
Build data.js from your own PDF. Run this in the remedy-pwa folder:
    python3 make_data.py "FIND_YOUR_REMEDY.pdf"
Needs Poppler's pdftotext on PATH. Requires remedy_search.py in the same folder.
"""
import json, sys
from pathlib import Path
from remedy_search import build

if len(sys.argv) < 2:
    sys.exit('Usage: python3 make_data.py "FIND_YOUR_REMEDY.pdf"')
entries = build(sys.argv[1], "remedy_index.json")
Path("data.js").write_text("window.REMEDIES = " + json.dumps(entries, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"data.js written with {len(entries)} diseases")
