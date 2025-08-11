import os, zipfile, pathlib

base = pathlib.Path(__file__).resolve().parents[1]
out = base / 'groq-pr-reviewer.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
    for p in base.rglob('*'):
        if p.is_file():
            zf.write(p, p.relative_to(base))
print('Created', out)
