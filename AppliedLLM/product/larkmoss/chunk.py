"""Version 0.4: cutting the shop's documents into chunks.

Three cuts, compared in session 04 on the tuning tickets:

    document   one chunk per document, whole
    section    one chunk per section: the text under one heading, with the document's
               title and the heading in front of it (the cut the product uses)
    window     fixed windows of WINDOW words, ignoring the headings

Every chunk keeps its document id and where it starts, so a hit can be checked
against the answer key's sentences (golden/rules_v2.md, Rule 6).
"""
import re

from larkmoss import docs

WINDOW = 30          # about one section (median 16 words, mean 22): 100 would be whole documents


def _sections(d):
    """(heading, body) pairs; the text before the first heading is under the title."""
    lines = d["text"].splitlines()
    title = lines[0].lstrip("# ").strip()
    out, head, body = [], title, []
    for ln in lines[1:]:
        if ln.startswith("## "):
            if "".join(body).strip():
                out.append((head, "\n".join(body).strip()))
            head, body = ln[3:].strip(), []
        else:
            body.append(ln)
    if "".join(body).strip():
        out.append((head, "\n".join(body).strip()))
    return title, out


def chunks(cut="section", documents=None):
    documents = documents or docs.load()
    out = []
    for d in documents:
        title, secs = _sections(d)
        if cut == "document":
            body = "\n\n".join(b for _, b in secs)
            out.append({"id": d["id"], "doc": d["id"], "title": title, "heading": None,
                        "text": f"{title}\n\n" + "\n\n".join(
                            (f"{h}\n{b}" if h != title else b) for h, b in secs),
                        "body": body})
        elif cut == "section":
            for k, (h, b) in enumerate(secs):
                head = title if h == title else f"{title}: {h}"
                out.append({"id": f"{d['id']}#{k}", "doc": d["id"], "title": title,
                            "heading": h, "text": f"{head}\n{b}", "body": b})
        elif cut.startswith("window"):              # "window", or "window60" for 60 words
            size = int(cut[6:] or WINDOW)
            words = " ".join(b for _, b in secs).split()
            for k in range(0, len(words), size):
                b = " ".join(words[k:k + size])
                out.append({"id": f"{d['id']}@{k}", "doc": d["id"], "title": None,
                            "heading": None, "text": b, "body": b})
        else:
            raise ValueError(cut)
    return out


def _norm(s):
    return re.sub(r"\s+", " ", s.replace("- ", " ")).strip()


def holds(chunk, span):
    """Does this chunk hold the key's sentences whole?"""
    return chunk["doc"] == span["doc"] and _norm(span["text"]) in _norm(chunk["body"])


def hit(fetched, answer_spans):
    """A hit: every group of the key has one alternative inside one fetched chunk."""
    if not answer_spans:
        return None
    return all(any(holds(c, a) for c in fetched for a in group) for group in answer_spans)
