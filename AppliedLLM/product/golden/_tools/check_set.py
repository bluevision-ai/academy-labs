"""Checks on a draft test set: the grid's counts, order numbers, digits, near-duplicates.
Usage: python golden/_tools/check_set.py RAW.yml"""
import yaml, sys, collections, difflib, re, itertools
raw = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
dev = yaml.safe_load(open("golden/dev.yml", encoding="utf-8"))
print(len(raw))
grid = collections.Counter((t, h if h else "clear") for t, o, h, x in raw)
for ty in ("returns", "shipping", "damaged", "order", "other"):
    print(ty, {k[1]: v for k, v in grid.items() if k[0] == ty}, sum(v for k, v in grid.items() if k[0] == ty))
nums = collections.Counter(o for t, o, h, x in raw if o)
print("dup order numbers", [n for n, c in nums.items() if c > 1])
devnums = {d["order"] for d in dev if d["order"]} | {4744}
print("clash with dev", [n for n in nums if n in devnums])
for t, o, h, x in raw:
    if o and h != "number_in_words" and not re.search(rf"(?<!\d){o}(?!\d)", x): print("digits missing", o, x)
    if o and h == "number_in_words" and re.search(rf"(?<!\d){o}(?!\d)", x): print("words ticket has digits", x)
norm = lambda s: re.sub(r"\d+", "#", s.lower())
texts = [x for *_, x in raw]
pairs = []
for i, j in itertools.combinations(range(len(texts)), 2):
    r = difflib.SequenceMatcher(None, norm(texts[i]), norm(texts[j])).ratio()
    if r > 0.7: pairs.append((round(r, 2), texts[i], texts[j]))
for d in dev:
    for x in texts:
        r = difflib.SequenceMatcher(None, norm(d["text"]), norm(x)).ratio()
        if r > 0.7: pairs.append((round(r, 2), "DEV " + d["text"], x))
for p in sorted(pairs, reverse=True): print(p)
