# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Markdown report -> PDF.  Needs `pip install markdown` and Chrome or Chromium.   build_pdf.py REPORT.md [OUT.pdf]"""
import pathlib, re, shutil, subprocess, sys, tempfile
import markdown
s = pathlib.Path(sys.argv[1]).resolve(); branch = (re.search(r'branch `([^`]+)`', s.read_text()) or [0, 'main'])[1]; title = s.read_text().splitlines()[0].lstrip('# ')     # both come from the report itself
o = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else s.with_suffix(".pdf")).resolve(); b = markdown.markdown(s.read_text(), extensions=["tables", "fenced_code", "toc", "sane_lists"])
b = re.sub(r'src="([^":]+)"', lambda m: f'src="{(s.parent / m[1]).resolve().as_uri()}"', b); b = re.sub(r'href="(\.\./[^"]+)"', lambda m: 'href="https://github.com/forestgeeke-sudo/Dacians-0AD/blob/' + branch + '/' + m[1][3:] + '"', b)
b = re.sub(r'<p>((?:<img[^>]*>\s*)+)</p>', lambda m: "".join(f'<figure>{i}<figcaption>{re.search(r"alt=.([^>]*?). src", i)[1]}</figcaption></figure>' for i in re.findall(r"<img[^>]*>", m[1])), b)
css = """@page{size:A4;margin:17mm 16mm 18mm}body{font:10.2pt/1.45 'DejaVu Sans','Noto Sans',sans-serif;color:#1d2321}h1{font-size:21pt;margin:0 0 4pt}h2{font-size:14.5pt;margin:20pt 0 6pt;border-bottom:1px solid #b9c2bd;padding-bottom:3pt;break-after:avoid}h3{font-size:11.6pt;margin:14pt 0 4pt;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:7pt 0;font-size:8.9pt}th,td{border:1px solid #c5cdc9;padding:3.5pt 5.5pt;text-align:left;vertical-align:top;overflow-wrap:break-word}th{background:#e9eeeb}tr{break-inside:avoid}pre{background:#f2f5f3;padding:7pt;font-size:7.8pt;line-height:1.4;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}code{font-family:'DejaVu Sans Mono',monospace;font-size:88%}
figure{margin:9pt 0;break-inside:avoid;text-align:center}img{max-width:100%;max-height:105mm}figcaption{font-size:8.4pt;color:#4d5a54;margin-top:2pt}a{color:#1c5a86;text-decoration:none}"""
c = next((x for x in map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome")) if x), None) or sys.exit("Chrome or Chromium not found")
with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
    h = pathlib.Path(t) / "r.html"; h.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>{css}</style><body>{b}</body></html>')
    subprocess.run([c, "--headless", "--disable-gpu", f"--user-data-dir={t}/p", "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={o}", h.as_uri()], check=True, capture_output=True, timeout=90)
print(o, o.stat().st_size)
