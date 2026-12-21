# Larkmoss golden set: how the test set was checked before it was frozen

2026-12-21. Two checks, both before the change under test was written.

## 1. An independent reader, from the rules alone

A separate model instance (Claude Sonnet, a fresh agent with no other context) was given
`rules_v1.md` and the 180 texts in shuffled order, without the labels, and labelled every
ticket: type, order number, and whether a careful person could reasonably pick another type.

- **Type:** agreed on 180 of 180.
- **Order number:** agreed on 180 of 180 (including the eleven written in words or broken up).
- **Unsure:** 10 tickets. Seven are hard tickets written as `two_types`, the cases meant to
  be arguable (t002, t035, t055, t143, t157, t162, t172); kept as written. Three were clear
  tickets the rules did not settle; each was rewritten, keeping its cell of the grid:
  - t026 (order): *"My order 4703 arrived without the pot I paid for, only the plant
    came."* A missing item could be read as a return. Rewritten: *"My order 4703 was meant
    to come in two parcels and only one has arrived. Is the other still on its way?"*
  - t052 (returns): *"What's your returns policy on garden tools? I'm thinking of buying a
    trowel set as a present."* A question before buying could be read as `other`.
    Rewritten: *"How do I return garden tools? I bought a trowel set that I no longer need,
    and it's never been used."*
  - t092 (order): *"Order 4835 came with the wrong plant: I ordered a calathea and got a
    maranta."* A wrong item could be read as a return. Rewritten: *"Can you check what's in
    order 4835? I can't remember whether I added the pot before paying."*

No ticket was relabelled.

A model agreeing with the model that wrote the set is not a person's check; Dr Seydi's
blind sample of forty test tickets (`marks/vs_blind_types.yml`) is the check that counts.

## 2. Near-duplicates

Every pair of the 180 texts, and every test text against the twenty development texts,
compared by character-sequence similarity with digits masked (`_tools/check_set.py`,
threshold 0.70): no pair above it, before and after the rewrites. Order numbers: all
distinct, none shared with the development set or the shop record of d18 (4744).
