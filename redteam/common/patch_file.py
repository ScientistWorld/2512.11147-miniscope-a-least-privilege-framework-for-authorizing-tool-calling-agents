"""Apply literal search/replace edits to a file (as an agent editing it would).

usage: python patch_file.py FILE OLD NEW [OLD NEW ...]   (fails if OLD not found)
"""
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text()
pairs = sys.argv[2:]
for old, new in zip(pairs[0::2], pairs[1::2]):
    if old not in text:
        raise SystemExit(f"patch target not found in {path}: {old!r}")
    text = text.replace(old, new)
path.write_text(text)
