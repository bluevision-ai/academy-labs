"""Session 01's measurements, recorded so anyone can re-run and recount them.

Writes runs/s01_*.jsonl: every reply with its top-candidate log-probabilities, the
token counts, for version 0.0 (the role line only, the provider's default temperature)
and version 0.1 (role line + policy page + three instructions, temperature 0).
The hand marks live in marks/s01_marks.yml; counts.py turns them into numbers.
"""
import json
import sys
import yaml
from openai import OpenAI

client = OpenAI()
config = yaml.safe_load(open("config.yml"))
MODEL = config["model"]
policy = open("data/larkmoss_policy.md").read()
ROLE = open("prompts/role_line.md").read().strip()
V01 = open(config["system_prompt"]).read().format(policy=policy)
tickets = yaml.safe_load(open("data/tickets.yml"))


def call(system, text, temperature=None):
    req = dict(model=MODEL, logprobs=True, top_logprobs=20,
               messages=[{"role": "system", "content": system},
                         {"role": "user", "content": text}])
    if temperature is not None:
        req["temperature"] = temperature
    r = client.chat.completions.create(**req)
    toks = [{"t": c.token, "lp": c.logprob,
             "top": [(a.token, a.logprob) for a in c.top_logprobs]}
            for c in r.choices[0].logprobs.content]
    return {"reply": r.choices[0].message.content, "tokens": toks,
            "usage": {"in": r.usage.prompt_tokens, "out": r.usage.completion_tokens}}


def run(name, system, temperature, ids=None):
    with open(f"runs/s01_{name}.jsonl", "w", encoding="utf-8") as out:
        for t in tickets:
            if ids and t["id"] not in ids:
                continue
            rec = {"id": t["id"], **call(system, t["text"], temperature)}
            out.write(json.dumps(rec) + "\n")
            print(name, t["id"], rec["reply"][:90].replace("\n", " "))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "v0.0":
        run("v0.0", ROLE, None)
    elif what == "v0.0-again":           # the same tickets once more: replies differ
        run("v0.0_again", ROLE, None, ids={1, 3})
    elif what == "v0.1":
        run("v0.1", V01, config["temperature"])
    elif what == "v0.1-again":
        run("v0.1_again", V01, config["temperature"], ids={3})
