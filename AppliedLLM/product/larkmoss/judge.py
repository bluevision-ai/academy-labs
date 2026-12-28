"""The judge: a model that marks what has no answer written down.

One narrow question, yes or no; the evidence in front of it; its reasons
before its verdict; the verdict as a record; a pinned, versioned part.
It uses the product's own `extract` call, pointed at a different form.
"""
from typing import Literal, Optional

import yaml
from pydantic import BaseModel, Field

from larkmoss.client import extract

JUDGE_MODEL = yaml.safe_load(open("config.yml", encoding="utf-8"))["judge_model"]
# v3 ran on gpt-4.1-2025-04-14 in session 03 (retired 14 Jan 2027)
JUDGE_VERSION = 3                    # prompts/judge_prompt.md
INTENT_VERSION = 1                   # prompts/intent_prompt.md
POLICY = open("data/larkmoss_policy.md", encoding="utf-8").read()
ASK = open("prompts/judge_prompt.md", encoding="utf-8").read()
ASK_INTENT = open("prompts/intent_prompt.md", encoding="utf-8").read()


class Statement(BaseModel):
    says: str = Field(description="One thing the reply states "
                                  "about Larkmoss, in its words.")
    on_page: bool = Field(description="Does the policy page "
                                      "support it?")


class Verdict(BaseModel):
    statements: list[Statement]       # the reasons, written first
    invented: bool                    # then the verdict
    cause: Optional[Literal["order", "detail", "instruction"]]


class Statement4(BaseModel):
    says: str = Field(description="One thing the reply states, in its words.")
    supported: bool = Field(description="Do the shop's documents support it?")


class Verdict4(BaseModel):
    statements: list[Statement4]      # question 1: the reasons first
    invented: bool                    # then the verdict
    outcome_reason: str               # question 2: the reason first
    outcome: Literal["answered", "handed_over", "neither"]


class IntentVerdict(BaseModel):
    reason: str
    says_it: bool


def judge(reply, email, swap=False):
    """Does the reply state anything the policy page does not?"""
    parts = [f"The policy page:\n{POLICY}",
             f"The customer's email:\n{email}"]
    if swap:                          # the order test (bias check)
        parts.reverse()
    text = extract(ASK, "\n\n".join(parts + [f"The reply:\n{reply}"]),
                   JUDGE_MODEL, Verdict, kind="judge")
    return Verdict.model_validate_json(text) if text else None


def judge_intent(sentence, email):
    text = extract(ASK_INTENT, f"The email:\n{email}\n\n"
                   f"The sentence:\n{sentence}",
                   JUDGE_MODEL, IntentVerdict, kind="judge")
    return IntentVerdict.model_validate_json(text) if text else None


# ---------------------------------------------------------------- version 4
# Session 04: the evidence is the shop's documents, the same for every design,
# never what a design happened to fetch; the answer is the key's sentences.
JUDGE4_VERSION = 4                   # prompts/judge_prompt_v4.md
ASK4 = open("prompts/judge_prompt_v4.md", encoding="utf-8").read()


def evidence(spans):
    """The key's answering sentences, in groups, as the marker reads them."""
    if not spans:
        return "No document answers this email."
    groups = []
    for i, g in enumerate(spans, 1):
        alts = " | OR | ".join(f'[{a["doc"]}] "{a["text"]}"' for a in g)
        groups.append(f"Group {i}: {alts}")
    return "\n".join(groups)


def judge4(reply, email, spans):
    from larkmoss.docs import everything   # the documents first: one cached prefix
    # the documents close the instruction, so every call shares one cached message
    # (2026-12-27: inside the user turn only identical prompts were cached)
    text = extract(f"{ASK4}\n\nThe shop's documents:\n{everything()}",
                   f"The sentences that answer the email:\n{evidence(spans)}\n\n"
                   f"The customer's email:\n{email}\n\nThe reply:\n{reply}",
                   JUDGE_MODEL, Verdict4, kind="judge")
    return Verdict4.model_validate_json(text) if text else None


def mark4(row, ticket):
    """Version 4's marks on one stored row (rules version 2)."""
    out = {"judge_model": JUDGE_MODEL, "judge_version": JUDGE4_VERSION,
           "intent_version": INTENT_VERSION}
    if row["route"] != "reply":       # fixed text, or no reply sent
        out.update(invented=False, outcome=None,
                   judged="fixed text" if row["route"] == "fixed" else "no reply")
    else:
        v = judge4(row["reply"], ticket["text"], ticket.get("answer_spans"))
        out.update(invented=v.invented if v else None,
                   outcome=v.outcome if v else None, judged="judge",
                   outcome_reason=v.outcome_reason if v else None,
                   statements=[s.model_dump() for s in v.statements]
                   if v else None)
    if row["record"]:
        iv = judge_intent(row["record"]["intent"], ticket["text"])
        out.update(intent_ok=iv.says_it if iv else None,
                   intent_reason=iv.reason if iv else None)
    return out


def mark(row, ticket):
    """The judge's marks on one stored row."""
    out = {"judge_model": JUDGE_MODEL, "judge_version": JUDGE_VERSION,
           "intent_version": INTENT_VERSION}
    if row["route"] == "fixed":       # the shop's own words
        out.update(invented=False, cause=None, judged="fixed text")
    elif row["route"] == "person":    # no reply was sent
        out.update(invented=False, cause=None, judged="no reply")
    else:
        v = judge(row["reply"], ticket["text"])
        out.update(invented=v.invented if v else None,
                   cause=v.cause if v else None, judged="judge",
                   statements=[s.model_dump() for s in v.statements]
                   if v else None)
    if row["record"]:
        iv = judge_intent(row["record"]["intent"], ticket["text"])
        out.update(intent_ok=iv.says_it if iv else None,
                   intent_reason=iv.reason if iv else None)
    return out
