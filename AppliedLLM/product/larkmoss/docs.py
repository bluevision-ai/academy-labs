"""The shop's documents: read in a fixed order, printed whole, fingerprinted.

A document's id is its path under data/docs/ without `.md`: `handbook`,
`care/peace-lily`, `products/terracotta-pots`. The answer key names documents
by these ids (golden/rules_v2.md, Rule 6).
"""
import hashlib
import pathlib

ROOT = pathlib.Path("data/docs")


def paths():
    """The handbook, then the care guides, then the product sheets."""
    return ([ROOT / "handbook.md"] + sorted((ROOT / "care").glob("*.md"))
            + sorted((ROOT / "products").glob("*.md")))


def load():
    out = []
    for p in paths():
        text = p.read_text(encoding="utf-8")
        out.append({"id": p.relative_to(ROOT).with_suffix("").as_posix(),
                    "title": text.splitlines()[0].lstrip("# ").strip(),
                    "text": text})
    return out


def everything():
    """Every document, whole, as one text: the simple design."""
    return "\n\n".join(d["text"].strip() for d in load())


def fingerprint():
    """Changes when any document changes: stored with the index."""
    h = hashlib.sha256()
    for d in load():
        h.update(d["id"].encode() + b"\0" + d["text"].encode())
    return h.hexdigest()[:16]
