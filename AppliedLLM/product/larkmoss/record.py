"""The record: the form the model fills in, written so a program can hold it.

Three fields, in the order the model writes them. The definitions of the five
types go to the model as the field's description; the check at the bottom stays
with us, because it needs the customer's email, which the form has never seen.

Version 0.3: the form is versioned. Form 1 is version 0.2's; form 2 adds one
sentence to the definitions (the change under test, written 2026-12-21 after the
golden set was frozen). `form(n)` builds either, so the harness can run both.
These definitions are the assistant's copy; the answer key's rules live apart, in
golden/rules_v1.md, and do not change when this file does.

The verdict (golden/decision_rule.md, test set): form 2 fixed 5 tickets and broke
7, so it does not ship. Version 0.3 runs form 1; form 2 stays here, as tested.
"""
import re
from typing import Literal, Optional

from pydantic import BaseModel, Field

SCHEMA_VERSION = 1   # the form in use; stored with every harness row

TYPES = {
    "returns": "an item the customer wants to send back, wanted or faulty, "
               "for a refund or an exchange",
    "shipping": "where and when we deliver, and what it costs",
    "damaged": "a plant that arrived damaged or unhealthy",
    "order": "a question about one particular order the customer has placed",
    "other": "none of the four fits, or the email does not say",
}


DEFINITIONS = "; ".join(f"{k}: {v}" for k, v in TYPES.items())
Type = Literal["returns", "shipping", "damaged", "order", "other"]

# The change under test: one sentence for the three tickets
# filed wrong (a cracked pot, a dispatch question, collection).
SENTENCE = ("Faulty pots and tools are returns; when plants are "
            "dispatched is shipping, even for an order already "
            "placed; collecting in person is other.")
FORMS = {1: DEFINITIONS, 2: DEFINITIONS + ". " + SENTENCE}


def form(version=SCHEMA_VERSION):
    """The record's form, version 1 or 2."""
    class Record(BaseModel):
        intent: str = Field(description="What the customer wants, "
                                        "in one plain sentence.")
        type: Type = Field(description=FORMS[version])
        order: Optional[int] = Field(
            description="The order number the customer wrote, as a "
                        "whole number; null if the email gives none.")
    return Record


Record = form()


def check(record, ticket_text):
    """The rule the form cannot hold: the order number must appear, as a whole
    number, in the customer's email. Returns the error, or None when it holds."""
    if record.order is None:
        return None
    if re.search(rf"(?<!\d){record.order}(?!\d)", ticket_text):
        return None
    return (f"The order number {record.order} does not appear in the customer's "
            f"email. Use the number written there, or null if there is none.")
