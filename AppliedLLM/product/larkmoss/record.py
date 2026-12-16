"""The record: the form the model fills in, written so a program can hold it.

Three fields, in the order the model writes them. The definitions of the five
types go to the model as the field's description; the check at the bottom stays
with us, because it needs the customer's email, which the form has never seen.
"""
import re
from typing import Literal, Optional

from pydantic import BaseModel, Field

SCHEMA_VERSION = 1   # stored with every record from the harness on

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


class Record(BaseModel):
    intent: str = Field(description="What the customer wants, "
                                    "in one plain sentence.")
    type: Type = Field(description=DEFINITIONS)
    order: Optional[int] = Field(
        description="The order number the customer wrote, as a "
                    "whole number; null if the email gives none.")


def check(record, ticket_text):
    """The rule the form cannot hold: the order number must appear, as a whole
    number, in the customer's email. Returns the error, or None when it holds."""
    if record.order is None:
        return None
    if re.search(rf"(?<!\d){record.order}(?!\d)", ticket_text):
        return None
    return (f"The order number {record.order} does not appear in the customer's "
            f"email. Use the number written there, or null if there is none.")
