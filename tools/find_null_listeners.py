import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
js_files = sorted(p for p in (ROOT / "static" / "js").glob("*.js") if p.name != "mobile.js")
combined_markup = html + "\n" + "\n".join(p.read_text(encoding="utf-8") for p in js_files)

unsafe_listeners = []
for js_path in js_files:
    js = js_path.read_text(encoding="utf-8")
    for idx, line in enumerate(js.splitlines(), 1):
        m = re.search(r'^\s*([a-zA-Z0-9_$]+)\.addEventListener\(', line)
        if m:
            var = m.group(1)
            id_match = re.search(rf'const\s+{var}\s*=\s*document\.getElementById\([\'\"]([^\'\"]+)[\'\"]\)', js)
            if id_match:
                el_id = id_match.group(1)
                if f'id="{el_id}"' not in combined_markup and f"id='{el_id}'" not in combined_markup:
                    unsafe_listeners.append((js_path.name, idx, line.strip(), var, el_id))

print(f"Direct addEventListener on elements NOT in index.html/JS templates: {len(unsafe_listeners)}")
for fname, line_num, code, var, el_id in unsafe_listeners:
    print(f"[{fname}:{line_num}] {var} (id='{el_id}') missing! Code: {code}")
