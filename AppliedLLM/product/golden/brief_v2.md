# Larkmoss golden set, version 2: the brief

Frozen 2026-12-26 with `dev_v2.yml`, `tune_v2.yml` and `test_v2.yml`, before any search code
was written (version 0.4). Version 1 (`brief.md`, `dev.yml`, `test.yml`) stays as it was:
session 03's numbers are read from it.

## What changed, and why

Version 0.4 gives the assistant the shop's documents (59 of them, `data/docs/`, frozen in
commit 69b3118). To grade a search, every ticket must say **where its answer is written**,
and the set needs tickets that ask what the documents answer. So version 2:

- labels every ticket again under `rules_v2.md`: `type`, `order`, and two new fields,
  `answer_spans` (the sentences that answer it, Rule 6) and `cover` (all, part, none);
- moves eighteen test tickets that had been read to the development set (Dr Seydi's
  disagreements of 2026-12-26 and the eight seen while his form was made), replaced by
  eighteen fresh tickets written to the same cells;
- adds 220 new tickets about what the documents say, and a **tuning set**, so the search
  is tuned on tickets that are neither development nor test.

| File | Tickets | Use |
|---|---|---|
| `dev_v2.yml` | 38 | the 20 of sessions 01-02 and the 18 moved: read, argued about, named one by one |
| `tune_v2.yml` | 60 | new tickets: the search's settings are chosen on these alone |
| `test_v2.yml` | 340 | 162 old test tickets, 18 replacements, 160 new: unread, counts only |

A test ticket opened to find out why its mark changed moves to development, as before.

## How the new tickets were written

- **From cards, by a writer who never saw the documents.** A card author, who read the
  documents, wrote 238 cards (a situation, the type, an order number or none, and the kind
  of ticket). A separate writer turned each card into an email from the card alone, so no
  email copies the documents' wording unless its card says it must (`exact_term`).
- **Kinds** (new tickets): `own_words` 90, `exact_term` 45 (a product code or the shop's own
  term), `not_covered` 35, `two_passages` 30, `two_asks` 20, the type grid's replacements 18.
- **Synthetic**, written by Claude (Anthropic); the assistant runs on OpenAI's `gpt-6-luna`.
- **Split before labelling**, stratified by kind: tuning 60, test 160 (+ the 18 replacements).

## How every ticket was labelled

- **Three readers, independent of the search and of each other**, each given `rules_v2.md`,
  the 59 documents and a shuffled third of all 438 tickets (id and text only): labels
  `labels_{1,2,3}.yml`. Their transcripts show no read of any key.
- **A fourth reader** labelled a sample of 60 blind, then adjudicated (details in
  `check_v2.md`). The adjudicated file is `_build/labels_final.yml`.
- **Every span checked by script**: each `text` occurs in its document word for word
  (whitespace collapsed): 473 spans, 0 failures.

## Measured before freezing

- **Agreement with version 1's types** on the 200 old tickets: 200 of 200; order numbers
  200 of 200.
- **Near-duplicates** over all 438 (character similarity, digits masked, as `check.md`):
  no pair above 0.70.
- **Words shared with the answer** (share of an email's content words that appear in its
  answering sentences, median): 0.10 to 0.13 for most kinds, 0.23 to 0.27 for two-ask
  tickets (`_build/word_overlap.json`). Customers mostly do not use the documents' words.
