"""Assemble the version-2 golden files from the adjudicated labels (golden/_build/).

    dev_v2.yml   the 20 development tickets + the 18 test tickets moved out of test
    tune_v2.yml  60 new tickets, for tuning the search (cut, amount fetched, fusion)
    test_v2.yml  the 162 old test tickets left + 18 replacements + 160 new

Run from the product folder: python golden/_tools/assemble_v2.py. Prints counts only.
The v1 files (dev.yml, test.yml) stay as they were: session 03's numbers read them."""
import collections
import yaml

B = "golden/_build/"
MOVED = "t109 t035 t011 t017 t057 t067 t071 t007 t026 t004 t058 t139 t137 t165 t033 t019 t158 t159".split()

load = lambda f: yaml.safe_load(open(f, encoding="utf-8"))
lab = {r["id"]: r for r in load(B + "labels_final.yml")}
dev1, test1 = load("golden/dev.yml"), load("golden/test.yml")
cards = {c["id"]: c for c in load(B + "cards.yml")}
emails = {e["id"]: e["text"] for e in load(B + "emails.yml")}
split = load(B + "split.yml")
assert len(lab) == 438 and set(MOVED) <= {t["id"] for t in test1}


def row(i, text, kind, src):
    L = lab[i]
    return {"id": i, "text": text, "type": L["type"], "order": L["order"], "cover": L["cover"],
            "answer_spans": L["answer_spans"], "kind": kind, "source": src, "rules_version": 2}


def old(t, src):
    kind = t["hard"] or "clear"
    return row(t["id"], t["text"], kind, src)


dev = [old(t, "v1 dev") for t in dev1] + [old(t, "v1 test, moved") for t in test1 if t["id"] in MOVED]
tune = [row(i, emails[i], cards[i]["kind"], "v2 new") for i in cards if split[i] == "tune"]
test = ([old(t, "v1 test") for t in test1 if t["id"] not in MOVED]
        + [row(i, emails[i], cards[i]["kind"], "v2 replacement" if i.startswith("r") else "v2 new")
           for i in cards if split[i] == "test"])
assert len({r["id"] for r in dev + tune + test}) == 438

HEAD = ("# Larkmoss golden set, version 2 ({name}). Labelled under golden/rules_v2.md; "
        "see golden/brief_v2.md.\n")
for name, rows in (("dev_v2", dev), ("tune_v2", tune), ("test_v2", test)):
    with open(f"golden/{name}.yml", "w", encoding="utf-8") as f:
        f.write(HEAD.format(name=name))
        yaml.safe_dump(rows, f, allow_unicode=True, sort_keys=False, width=1000)
    print(name, len(rows), dict(collections.Counter(r["cover"] for r in rows)),
          dict(collections.Counter(r["type"] for r in rows)))
