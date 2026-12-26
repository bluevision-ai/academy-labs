# Larkmoss golden set, version 2: how the key was checked before it was frozen

2026-12-26, before any search code.

## 1. A second reader, blind, on a sample

A fresh agent (no other context) read `rules_v2.md` and the 59 documents, labelled 60
tickets drawn at random (20 from each first reader's batch, `Random(27)`) and wrote them
(`_build/second_read_labels.yml`) before opening any first reader's labels.

| Field | Agreed |
|---|---|
| type | 59 / 60 |
| order number | 60 / 60 |
| cover | 59 / 60 |
| answer sentences, the same hit | 60 / 60 (57 the very same sentences) |

The type disagreement (t157: a damaged plant and a faulty pot in one email) was a case the
rules answered two ways; Rule 2.9 now settles it, for the first reader. The cover
disagreement (t132, an exchange) was corrected.

## 2. Adjudication

The same reader then made the key consistent (`_build/adjudication.md`, every change with its
rule): 13 fields on 11 tickets.

- Four tickets whose label differed from its card's intended type: three changed (two to
  `other` under Rule 2.7, one to `order` under Rule 2.1), one kept.
- One guarantee claim to `other` (Rule 2.7).
- Plants unwell on arrival made consistent (Rule 2.3): three tickets' spans or cover.
- Exchanges: three tickets cover `all` to `part` (the documents do not mention exchanges).
- One inference removed (a plant with no guide is not covered by another plant's guide).

## 3. The rules, amended before the freeze

The readers met three cases the rules decided two ways. Each was settled in `rules_v2.md`,
marked with the date, before the key was frozen and before any search code: **2.7** (a claim
on the 30-day guarantee is `other`), **2.8** (the line between 2.3 and 2.7 is seven days),
**2.9** (which rule wins: 2.1, then 2.3, then 2.5). Re-applying 2.8 and 2.9 changed no label.

Dr Seydi's blind form (`marks/vs_blind_types_v2.yml`) was made from `rules_v2.md` before
these three were added; his agreement is reported with that noted.

## 4. Near-duplicates and order numbers

No pair of the 438 texts above 0.70 (`_tools/check_set.py`'s measure). Order numbers agree
with version 1 on every old ticket and with the cards on every new one.
