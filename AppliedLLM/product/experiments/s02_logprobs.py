"""Session 02's second export: the model's own candidates at the type position.

Reads the no-list run of experiments/s02_ask.py (the form was NOT in front of the
model) and writes, per ticket, the top candidates and their probabilities at the
token where the model wrote the value of `type`, and at the first token. For each
position it also works out what the mask would do: which of the shown candidates
can begin one of the five allowed words (or are one of them), and the probabilities
shared out again among those survivors. It records which ticket the lecture's
figure uses and which the quiz uses, and why. Usage:

    python experiments/s02_logprobs.py OUT   # -> OUT/s02_logprobs.json
"""
import json
import math
import sys
import yaml

ALLOWED = ["returns", "shipping", "damaged", "order", "other"]
tickets = {t["id"]: t for t in yaml.safe_load(open("data/tickets.yml"))}


def type_position(tokens):
    """Index of the token the model wrote right after `"type": "`."""
    acc = ""
    for i, t in enumerate(tokens):
        if '"type"' in acc and acc.rstrip().endswith('"') and acc.count('"') >= 3:
            return i
        acc += t["t"]
    return None


def survives(token):
    """Can this token begin one of the allowed words (or be one, with the closing
    quote)? That is the only question the mask asks."""
    s = token
    return any(w.startswith(s) or s in (w, w + '"') for w in ALLOWED)


def masked(top):
    """The shown candidates under the mask: survivors kept, their probabilities
    shared out again so they sum to one (over the shown candidates)."""
    keep = [(w, p) for w, p in top if survives(w)]
    z = sum(p for _, p in keep)
    return [(w, p / z) for w, p in keep] if z else []


def describe(tok):
    top = [(w, math.exp(lp)) for w, lp in tok["top"]]
    return {"drew": tok["t"], "p": math.exp(tok["lp"]),
            "top": [{"token": w, "p": p, "survives": survives(w)} for w, p in top],
            "survivors_share": sum(p for w, p in top if survives(w)),
            "masked": [{"token": w, "p": p} for w, p in masked(top)]}


rows = [json.loads(l) for l in open("runs/s02_ask_nolist.jsonl", encoding="utf-8")]
out = {"model": yaml.safe_load(open("config.yml"))["model"], "allowed": ALLOWED,
       "run": "runs/s02_ask_nolist.jsonl (version 0.1's prompt + the one-sentence ask, no list of words)",
       "tickets": {}}
for r in rows:
    i = type_position(r["tokens"])
    out["tickets"][r["id"]] = {"label": tickets[r["id"]]["type"],
                               "type_position": describe(r["tokens"][i]) if i is not None else None,
                               "first_token": describe(r["tokens"][0])}
json.dump(out, open(f"{sys.argv[1]}/s02_logprobs.json", "w"), indent=1)
for tid, t in out["tickets"].items():
    tp = t["type_position"]
    print(tid, t["label"], repr(tp["drew"]), round(tp["p"], 3), "survivors share %.3f" % tp["survivors_share"],
          [(m["token"], round(m["p"], 3)) for m in tp["masked"][:4]])
