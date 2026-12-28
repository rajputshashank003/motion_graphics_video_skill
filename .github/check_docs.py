"""Checks what readers rely on: links between files, JSON, skill headers, and that summary.md names every file."""
import json
import pathlib
import re
import subprocess
import sys

files = [pathlib.Path(f) for f in subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()]
files = [f for f in files if f.exists()]
bad = []
for f in files:
    if f.suffix == ".json" and f.name != "package-lock.json":
        try:
            json.loads(f.read_text())
        except ValueError as e:
            bad.append(f"{f}: {e}")
    if f.suffix == ".md":
        text = re.sub(r"```.*?```", "", f.read_text(), flags=re.S)
        for link in re.findall(r"\]\(([^)#\s]+)", text):
            if not link.startswith(("http", "mailto:")) and not (f.parent / link).exists():
                bad.append(f"{f}: broken link {link}")
    if f.name == "SKILL.md":
        head = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", f.read_text())
        if not head or head[1] != f.parent.name or len(head[2]) > 1024:
            bad.append(f"{f}: needs a header with name `{f.parent.name}` and a description of at most 1024 characters")
summary = pathlib.Path("summary.md").read_text()
for f in files:
    if f.name not in summary and f.name != "summary.md" and f.parent.name != "scenes":
        bad.append(f"summary.md doesn't mention {f}")
print("\n".join(bad) or f"{len(files)} files, docs are fine")
sys.exit(bool(bad))
