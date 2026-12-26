"""The functions that talk to the model provider.

Swapping providers means rewriting this file and nothing else in the product.
"""
import threading
import time

import yaml
from openai import OpenAI

client = OpenAI()   # reads OPENAI_API_KEY from the environment
# gpt-6 models take a temperature only with reasoning off (config.yml)
EFFORT = yaml.safe_load(open("config.yml", encoding="utf-8")).get("reasoning_effort")
EXTRA = {"reasoning_effort": EFFORT} if EFFORT else {}
calls = []          # one entry per call made: what, tokens in and out, seconds
local = threading.local()   # local.log: the calls of the ticket this thread runs


def _note(kind, response, t0):
    details = getattr(response.usage, "prompt_tokens_details", None)
    entry = {"call": kind, "in": response.usage.prompt_tokens,
             "cached": getattr(details, "cached_tokens", 0) or 0,
             "out": response.usage.completion_tokens, "seconds": time.time() - t0,
             "model": response.model}
    calls.append(entry)
    if hasattr(local, "log"):
        local.log.append(entry)


def reply(system_prompt, ticket, model, temperature=None):
    request = {"model": model, "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": ticket}], **EXTRA}
    if temperature is not None:   # some models have none
        request["temperature"] = temperature
    t0 = time.time()
    response = client.chat.completions.create(**request)
    _note("reply", response, t0)
    return response.choices[0].message.content


def extract(instruction, ticket, model, schema, history=(), kind="record"):
    """Ask for a record, not a reply: the form goes with the request, and the
    provider enforces it at every draw. Returns the record's text (JSON), or
    None when no record came back (the model declined, or ran out of room).
    `history` carries a rejected record and its error for the one retry."""
    t0 = time.time()
    response = client.chat.completions.parse(
        model=model, temperature=0, **EXTRA,
        messages=[{"role": "system", "content": instruction},
                  {"role": "user", "content": ticket}, *history],
        response_format=schema)
    _note(kind, response, t0)
    choice = response.choices[0]
    if choice.message.refusal or choice.finish_reason != "stop":
        return None   # declined, or cut off: no record
    return choice.message.content
