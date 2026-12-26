"""Version 0.2: a checked record for every ticket, then the route.

For each ticket: ask for a record (the form rides with the request), check the one
rule the form cannot hold, ask again once with the error in the context, then route:
a ticket about one particular order gets the shop's fixed text and a person; every
other ticket gets a reply drafted with the record in front of the model.
"""
import json
import yaml
from pydantic import ValidationError
from larkmoss.client import extract, reply
from larkmoss.record import Record, check

config = yaml.safe_load(open("config.yml"))
model, temperature = config["model"], config["temperature"]
policy = open("data/larkmoss_policy.md").read()
system_prompt = open(config["system_prompt"]).read().format(policy=policy)
instruction = open(config["record_prompt"]).read()
fixed = yaml.safe_load(open(config["fixed_replies"]))
tickets = yaml.safe_load(open("data/tickets.yml"))

# ---------------------------------------------------------------- version 0.4
# What the shop knows: `knowledge` is none (version 0.3: the policy page), everything
# (all 59 documents in the prompt, the same every time, so the provider caches it) or
# retrieval (the search fetches the K nearest sections). Our instruction stays apart from
# the passages: a passage is text we fetched, never one of our own instructions.
KNOWLEDGE = config.get("knowledge", "none")
K = config.get("fetch", 7)
_v4 = {}
import threading
_v4_lock = threading.Lock()      # the harness runs eight threads: load once


def _knowledge():
    with _v4_lock:
        if "everything" in _v4:
            return _v4
        from larkmoss import docs
        _v4["everything"] = open(config["system_prompt_everything"], encoding="utf-8").read() \
            .format(documents=docs.everything())
        _v4["retrieval"] = open(config["system_prompt_retrieval"], encoding="utf-8").read()
    return _v4


def passages(ticket):
    """The K nearest sections, each under its title and heading, best first."""
    from larkmoss.search import Search
    with _v4_lock:
        if "search" not in _v4:
            _v4["search"] = Search("section")
    found = _v4["search"].top(ticket, K, "merged")
    return found, "\n\n".join(f"[{c['title'] if c['heading'] == c['title'] else c['title'] + ': ' + c['heading']}]\n{c['body']}"
                               for c in found)


def failed(text, error):
    """The rejected record and its error, for the context of the retry."""
    return [{"role": "assistant", "content": text},
            {"role": "user",
             "content": f"That record failed a check: {error}"}]


def checked_record(ticket, Record=Record):
    """The record, checked; one retry; then hand over (None)."""
    retry = []
    for attempt in (1, 2):                # one try, one retry
        text = extract(instruction, ticket, model, Record, retry)
        if text is None:                  # declined, or cut off
            return None, attempt
        try:
            record = Record.model_validate_json(text)   # shape
            error = check(record, ticket)               # our rule
        except ValidationError as e:
            record, error = None, str(e)
        if error is None:
            return record, attempt
        retry = failed(text, error)       # both into the context
    return None, 2                        # to a person


def route(record, ticket, knowledge=None):
    knowledge = knowledge or KNOWLEDGE
    if record is None:
        return "person", None
    if record.type == "order":
        key = "order_no_number" if record.order is None else "order"
        return "fixed", fixed[key].format(order=record.order).strip()
    context = (f"What this email is about (checked): "
               f"type {record.type}; order number {record.order}; "
               f"the customer wants: {record.intent}\n\n"
               f"The email:\n{ticket}")
    if knowledge == "none":
        text = reply(system_prompt, context, model, temperature)
    elif knowledge == "everything":
        text = reply(_knowledge()["everything"], context, model, temperature)
    elif knowledge == "retrieval":
        found, block = passages(ticket)
        from larkmoss import client as _client        # per thread: the harness runs eight
        _client.local.fetched = [c["id"] for c in found]
        text = reply(_knowledge()["retrieval"],
                     f"{context}\n\nPassages from the shop's documents, best match first:\n\n{block}",
                     model, temperature)
    else:
        raise ValueError(knowledge)
    return "reply", text


if __name__ == "__main__":
    with open("runs/v0.2.jsonl", "w", encoding="utf-8") as out:
        for t in tickets:
            record, calls = checked_record(t["text"])
            kind, text = route(record, t["text"])
            out.write(json.dumps({"id": t["id"], "record": record.model_dump() if record else None,
                                  "record_calls": calls, "route": kind, "reply": text}) + "\n")
