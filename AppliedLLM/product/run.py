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


def route(record, ticket):
    if record is None:
        return "person", None
    if record.type == "order":
        key = "order_no_number" if record.order is None else "order"
        return "fixed", fixed[key].format(order=record.order).strip()
    context = (f"What this email is about (checked): "
               f"type {record.type}; order number {record.order}; "
               f"the customer wants: {record.intent}\n\n"
               f"The email:\n{ticket}")
    text = reply(system_prompt, context, model, temperature)
    return "reply", text


if __name__ == "__main__":
    with open("runs/v0.2.jsonl", "w", encoding="utf-8") as out:
        for t in tickets:
            record, calls = checked_record(t["text"])
            kind, text = route(record, t["text"])
            out.write(json.dumps({"id": t["id"], "record": record.model_dump() if record else None,
                                  "record_calls": calls, "route": kind, "reply": text}) + "\n")
