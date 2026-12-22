import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
js_files = sorted(p for p in (ROOT / "static" / "js").glob("*.js") if p.name != "mobile.js")
combined_js = "\n".join(p.read_text(encoding="utf-8") for p in js_files)
combined_markup = html + "\n" + combined_js

total_checked = 0
missing = []
for js_path in js_files:
    js = js_path.read_text(encoding="utf-8")
    matches = re.findall(r"const\s+(\w+)\s*=\s*document\.getElementById\(['\"]([^'\"]+)['\"]\)", js)
    total_checked += len(matches)
    for var_name, el_id in matches:
        if f'id="{el_id}"' not in combined_markup and f"id='{el_id}'" not in combined_markup:
            has_listener = bool(re.search(rf"\b{var_name}\.addEventListener", js))
            missing.append((js_path.name, var_name, el_id, has_listener))

print(f"Total element references checked: {total_checked}")
print(f"Missing in HTML/JS templates: {len(missing)}")
for fname, var_name, el_id, has_listener in missing:
    print(f"  [{fname}] Var: {var_name:30} ID: {el_id:30} Direct addEventListener: {has_listener}")
