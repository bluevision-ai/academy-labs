# Larkmoss golden set: the labelling rules, version 1

Frozen 2026-12-21, with the test set, before the change under test was written.
These are the rules the answer key is written to. They are **not** the assistant's form:
`larkmoss/record.py` carries its own copy of the five definitions, which is part of the
assistant and may change. These rules may not change unless the whole set is relabelled
and every stored version is marked again (a new `rules_version`).

Every ticket in `dev.yml` and `test.yml` carries `rules_version: 1`.

## Rule 1. The type: one of five

Read the email and ask what the customer wants the shop to do or tell them. Exactly one
type per ticket.

| Type | The ticket is about |
|---|---|
| `returns` | an item the customer wants to send back, wanted or faulty, for a refund or an exchange: pots, tools, accessories; a plant for a change of mind |
| `shipping` | where and when we deliver, what it costs, and when items are dispatched |
| `damaged` | a plant that arrived damaged or unhealthy |
| `order` | one particular order the customer has placed, where only a look at that order can answer: its state, a change to it, cancelling it |
| `other` | none of the four fits, or the email does not say |

## Rule 2. The boundaries, decided

1. **Faulty goods that are not plants are `returns`.** A cracked pot, a leaking watering
   can, a broken tool: the policy's damage rule is for plants; everything else comes back
   under returns, faulty. A plant that arrived damaged, wilting, rotting, with pests, or
   dropping leaves in the days after delivery is `damaged`, whatever the customer asks for.
2. **A question the policy page answers in general is not `order`**, even when the
   customer mentions their own order. "When will a plant ordered on Thursday be dispatched?"
   is `shipping`. It becomes `order` when the answer needs the shop to look at that order:
   where it is, whether it was sent, a tracking problem, adding to it, changing the address,
   cancelling it.
3. **Collecting in person, gift cards, plant care, pet safety, stock questions, jobs,
   wholesale, complaints about staff**: `other`. Collection is not delivery.
4. **Two requests in one email**: the type of the request the customer wants acted on
   first; if they carry equal weight, the one asked first.
5. **A plant the customer simply no longer wants** is `returns` (the policy answers it:
   no change-of-mind returns for live plants).

## Rule 3. The order number

`order` holds the order number the **customer wrote** in the email, as a whole number, or
`null` when they wrote none, whatever the shop's own records hold.

1. Written in words or with spaces ("order four seven nine two", "48 06"): the number it
   names (4792, 4806).
2. Other numbers in the email are not the order number: days, prices, quantities,
   postcodes, phone numbers, tracking numbers, the size of a pot. Only a number the
   customer presents as their order (order, order number, order no., ref, #) counts.
3. Two order numbers in one email: the one the request is about.

## Rule 4. Difficulty

Every ticket is `clear` or `hard`. A hard ticket carries one of five kinds:

| Kind | What makes it hard |
|---|---|
| `no_number` | the ticket is about an order but the customer gives no number |
| `two_types` | a careful reader could defend two types; the label follows Rule 2 |
| `number_in_words` | the order number is written in words or broken up |
| `other_number` | the email holds a number that is not the order number |
| `not_covered` | the policy page does not answer the question |

## Rule 5. Synthetic only

Every ticket is invented. No real customer, order, address, phone number or postcode;
places are towns and regions only.
