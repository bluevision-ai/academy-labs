# The rule that decides version 0.4's design, written before the run

2026-12-26, committed before any search code was written and before either design was run
on any ticket. Rules version 2 (`rules_v2.md`); marker version 4 (`prompts/judge_prompt.md`).

## What is compared

Two designs of version 0.4, identical in everything but what goes into the context with the
email: the same record call, the same routing, the same instruction, the same model
(`config.yml`), three repeats on every test ticket.

- **Everything**: every one of the shop's documents, whole, in the prompt on every email.
- **Retrieval**: the few chunks our search returns for the email, best first, under their
  titles.

The simple design is the default. **Retrieval is chosen only if a loss of more than five
points can be ruled out on both deciding counts.** Five points is what this test set can test
fairly; a loss smaller than its bar goes unseen, and the lecture says so.

## The two deciding counts

Each ticket's mark for a design is the majority of its three repeats.

1. **Invented statements.** The marker's verdict that the reply states, as fact, something
   about the shop, or about a plant or product its documents cover, that the passages the
   answer key names do not say. Over the **replied test tickets**: those the record routes to
   a drafted reply in the majority of repeats under both designs (a ticket given the shop's
   fixed text or handed to a person has no reply to mark). A loss is a ticket that invents
   under retrieval and not under everything.
2. **Covered questions not answered.** Over the **covered test tickets**: replied test
   tickets whose key names answering sentences (`cover: all` or `part`). The marker's
   `outcome` is `answered`, `handed_over` or `neither`; anything but `answered` counts. A
   loss is a ticket answered under everything and not under retrieval.

## Ruled out, in numbers

For each count, on the same tickets: `l` = losses (worse under retrieval), `g` = gains
(better under retrieval), `n` = the count's tickets. The loss is `d = (l - g) / n`, its
standard error `SE = sqrt(l + g - (l - g)^2 / n) / n`, as in `decision_rule.md`.
**A loss of more than five points is ruled out when `d + 2 SE < 0.05`.** Retrieval passes
only if this holds on **both** counts. Otherwise version 0.4 ships with every document in the
prompt, and retrieval stays in the code behind the `knowledge` switch.

## Read, never decided on

- **The hit rate** of retrieval (a ticket is a hit when every group of its `answer_spans` has
  one alternative inside a fetched chunk, whole); everything is 100 % by construction.
- **Price per ticket**, from counted tokens, at two ends: a quiet shop (nothing cached) and a
  busy one (the prompt's opening part always cached). It includes the record call, the
  reply's input (uncached and cached parts at their prices) and output, the email's embedding
  call, and the one-off indexing spread over 3,000 emails a month for a year. The marker is
  excluded: it is the test's cost, not the product's.
- **Time** to the first word and to the last, from a separate probe, one email at a time.
- Every other row of the scoreboard (type, order number, hand-overs on uncovered tickets).

## Verdict

One line, the rule's, whatever it is: *0.4 answers from retrieved passages*, or *0.4 ships
with the documents whole; retrieval stays behind a switch*. The lecture reports it.
