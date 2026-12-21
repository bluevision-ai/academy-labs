# Larkmoss golden set: the brief the test set was written from

Frozen 2026-12-21 with the test set (`test.yml`), before the change under test was written.

## What the set is for

To score every version of the Larkmoss assistant on the same tickets, kept apart from the
ones we tune on. Two parts:

- **Development set** (`dev.yml`): the twenty tickets of sessions 01-02. Read, tuned on,
  argued about. The harness names them ticket by ticket.
- **Test set** (`test.yml`): a hundred and eighty new tickets, kept unread while we make
  changes. The harness prints only counts for it. A test ticket that is opened to find out
  why its mark changed moves to the development set and is replaced by a fresh one, written
  to the same cell of the grid.

## How the test set was written

- **Synthetic.** Every ticket is invented (rules_v1.md, Rule 5).
- **Written by a different model from the one tested.** Written by Claude (Anthropic) for
  this course; the assistant under test runs on OpenAI's `gpt-4.1-mini-2025-04-14`, so the
  test is not written in the assistant's own style.
- **Written to a cell.** Each ticket was written to a chosen type and difficulty (the grid
  below), in the voice of a customer of a small UK plant shop: short, plain, sometimes
  careless; places are towns and regions only.
- **Checked against the rules.** An independent reader (a separate model instance, given
  `rules_v1.md` and the texts, not the labels) labelled every ticket; every disagreement was
  read again and the ticket rewritten or relabelled (counts in `check.md`).
- **Near-duplicates removed.** Every pair of tickets, and every test ticket against the
  twenty development tickets, compared by text similarity; the close pairs rewritten
  (`check.md`).
- **Frozen**: committed before the one-sentence change to the assistant's form was written.

## The grid: type x difficulty

Thirty-six tickets per type, so each type's precision and recall carry error bars of the
same width; twenty-four clear and twelve hard in each.

| Type | clear | hard | of the hard: kinds |
|---|---|---|---|
| returns | 24 | 12 | two_types 4 · number_in_words 3 · other_number 3 · not_covered 2 |
| shipping | 24 | 12 | two_types 4 · other_number 3 · not_covered 3 · number_in_words 2 |
| damaged | 24 | 12 | no_number 4 · two_types 3 · other_number 3 · number_in_words 2 |
| order | 24 | 12 | no_number 4 · number_in_words 3 · other_number 3 · two_types 2 |
| other | 24 | 12 | two_types 6 · other_number 3 · number_in_words 3 |
| **all** | **120** | **60** | |

The hard kinds are defined in `rules_v1.md`, Rule 4. The grid's counts as frozen are
recomputed from `test.yml` by the harness; where this table and the file differ, the file
wins and `check.md` says why.
