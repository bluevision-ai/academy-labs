"""Session 02's first measurement: ask for the format, and see what comes back.

Two runs of the twenty tickets through version 0.1's system prompt with ONE sentence
added: reply only with JSON holding three fields. Run `nolist` names the fields and
nothing else; run `list` also gives the five allowed words for `type`. Every reply is
kept with its top-20 candidate log-probabilities at every token (runs/s02_ask_*.jsonl),
so the type position can be read later. Usage:

    python experiments/s02_ask.py nolist      # one call per ticket
    python experiments/s02_ask.py list
    python experiments/s02_ask.py measure OUT # numbers only -> OUT/s02_ask.json
"""
import json
import sys
from collections import Counter
import yaml
from openai import OpenAI

config = yaml.safe_load(open("config.yml"))
MODEL = config["model"]
policy = open("data/larkmoss_policy.md").read()
V01 = open(config["system_prompt"]).read().format(policy=policy)
ASK = ("\nReply only with JSON, with three fields: type (the kind of question), "
       "order (the order number) and intent (what the customer wants).")
LIST = " type must be one of: returns, shipping, damaged, order, other."
tickets = yaml.safe_load(open("data/tickets.yml"))
FIELDS = {"type", "order", "intent"}
ALLOWED = ["returns", "shipping", "damaged", "order", "other"]


def call(system, text):
    client = OpenAI()
    r = client.chat.completions.create(
        model=MODEL, temperature=config["temperature"], logprobs=True, top_logprobs=20,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": text}])
    toks = [{"t": c.token, "lp": c.logprob,
             "top": [(a.token, a.logprob) for a in c.top_logprobs]}
            for c in r.choices[0].logprobs.content]
    return {"reply": r.choices[0].message.content, "tokens": toks,
            "usage": {"in": r.usage.prompt_tokens, "out": r.usage.completion_tokens}}


def run(name, system):
    with open(f"runs/s02_ask_{name}.jsonl", "w", encoding="utf-8") as out:
        for t in tickets:
            rec = {"id": t["id"], **call(system, t["text"])}
            out.write(json.dumps(rec) + "\n")
            print(name, t["id"], rec["reply"][:100].replace("\n", " "))


def readable(reply):
    """Could a program read it at all: the reply, as sent, is one JSON object."""
    try:
        obj = json.loads(reply)
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def right_shape(obj):
    """Exactly our three fields, order a whole number or null, the others text."""
    return (obj is not None and set(obj) == FIELDS
            and (obj["order"] is None or (isinstance(obj["order"], int)
                                          and not isinstance(obj["order"], bool)))
            and isinstance(obj["type"], str) and isinstance(obj["intent"], str))


def measure(name):
    rows = [json.loads(l) for l in open(f"runs/s02_ask_{name}.jsonl", encoding="utf-8")]
    per = []
    for r in rows:
        obj = readable(r["reply"])
        per.append({"id": r["id"], "readable": obj is not None,
                    "shape": right_shape(obj),
                    "type": (obj or {}).get("type") if isinstance((obj or {}).get("type"), str) else None,
                    "order": (obj or {}).get("order"),
                    "order_text": isinstance((obj or {}).get("order"), str),
                    "on_list": isinstance((obj or {}).get("type"), str) and obj["type"] in ALLOWED,
                    "head": r["reply"][:40]})
    words = Counter(p["type"].strip().lower() for p in per if p["type"])
    return {"readable": sum(p["readable"] for p in per),
            "shape": sum(p["shape"] for p in per),
            "on_list": sum(p["on_list"] for p in per),
            "order_text": sum(p["order_text"] for p in per),
            "type_word_count": len(words),
            "conforming": sum(p["shape"] and p["on_list"] for p in per),
            "type_words": words.most_common(),
            "tickets": per}


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "nolist":
        run("nolist", V01 + ASK)
    elif what == "list":
        run("list", V01 + ASK + LIST)
    elif what == "measure":
        out = {"model": MODEL, "n": len(tickets), "allowed": ALLOWED,
               "instruction": ASK.strip(), "list_sentence": LIST.strip(),
               "nolist": measure("nolist"), "list": measure("list")}
        json.dump(out, open(f"{sys.argv[2]}/s02_ask.json", "w"), indent=1)
        for k in ("nolist", "list"):
            m = out[k]
            print(k, "readable", m["readable"], "shape", m["shape"], "on_list", m["on_list"], "order_text", m["order_text"],
                  "conforming", m["conforming"], m["type_words"])
