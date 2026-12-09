"""Version 0.1: run the assistant over the shop's twenty tickets."""
import json
import yaml
from larkmoss.client import reply

config = yaml.safe_load(open("config.yml"))
policy = open("data/larkmoss_policy.md").read()
template = open(config["system_prompt"]).read()
system_prompt = template.format(policy=policy)
tickets = yaml.safe_load(open("data/tickets.yml"))

with open("runs/v0.1.jsonl", "w") as out:
    for t in tickets:
        text = reply(system_prompt, t["text"], config["model"],
                     config["temperature"])
        record = {"id": t["id"], "reply": text}
        out.write(json.dumps(record) + "\n")
