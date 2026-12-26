# Larkmoss golden set v2: the blind second read

2026-12-26. A second reader labelled 60 of the 438 tickets (`second_read.yml`) from `rules_v2.md`
(with Rule 2.7) and the 59 documents alone, before opening any first reader's labels. Those blind
labels are `second_read_labels.yml` and were not changed afterwards. Every span in them was
checked: each occurs word for word in its document (whitespace collapsed), with 0 errors.

## Agreement with the first readers (60 tickets)

| Field | Agree | Of |
|---|---|---|
| type | 59 | 60 |
| order number | 60 | 60 |
| cover | 59 | 60 |
| spans, hit-equivalent | 60 | 60 |

Spans are hit-equivalent when every group on either side shares a sentence with some group on
the other side (an equally valid alternative counts). On 57 tickets the two readers chose exactly
the same sentences. The other 3 differ only in how much they took or in an extra alternative.
None of the three changes what a search must fetch:

- t080: the second reader took the first three Returns sentences as one run; the first reader took the first sentence only.
- n149: the second reader added the houseplant-compost sheet's "use our cactus compost" sentence as a fourth alternative.
- t132: the second reader took the first three Returns sentences; the first reader gave "unused pots and tools can then be returned" (Changing section) or the first Returns sentence as alternatives.

## Disagreements

- **t157 (type)**: second reader `returns`, first reader `damaged`. The email names a cracked pot first and a broken plant stem second, and asks nothing. Rule 2.5 (equal weight, so the one named first) gives `returns`. Rule 2.3 ("damaged, whatever the customer asks for") and the 48-hour clock on plants give `damaged`. Both readers have the same two span groups. **Either is defensible. The first reader's label is kept** and the case is flagged for the rules (see `adjudication.md`).
- **t132 (cover)**: second reader `part`, first reader `all`. The customer asks to swap a pot for a larger one. The documents cover returns but never mention exchanges, so the swap itself is unanswered. **The second reader is right (`part`).** This is fixed in `labels_final.yml` along with the other two exchange tickets, t097 and t064.
