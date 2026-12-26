"""Session 04: what the shop knows, counted (data/s04_corpus.json in the engine)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
from larkmoss.docs import load, fingerprint

docs = load()
kinds = {"handbook": [d for d in docs if d["id"] == "handbook"],
         "care": [d for d in docs if d["id"].startswith("care/")],
         "products": [d for d in docs if d["id"].startswith("products/")]}
hb = kinds["handbook"][0]["text"]
old = Path("data/larkmoss_policy.md").read_text(encoding="utf-8")
toxic = [d["id"] for d in kinds["care"] if "as toxic to dogs" in d["text"]]
out = {"documents": len(docs), "fingerprint": fingerprint(),
       "handbook_sections": re.findall(r"^## (.+)$", hb, re.M),
       "care_guides": len(kinds["care"]), "product_sheets": len(kinds["products"]),
       "care_toxic": len(toxic), "care_nontoxic": len(kinds["care"]) - len(toxic),
       "words": sum(len(d["text"].split()) for d in docs),
       "old_page": {"sections": re.findall(r"^## (.+)$", old, re.M), "words": len(old.split())},
       "source": "ASPCA Animal Poison Control Center, toxic and non-toxic plants list, read 2026-12-26"}
Path("../../../academy-engine/courses/AppliedLLM/session04/data/s04_corpus.json").write_text(
    json.dumps(out, indent=1), encoding="utf-8")
print({k: v for k, v in out.items() if k != "handbook_sections"}, len(out["handbook_sections"]))
