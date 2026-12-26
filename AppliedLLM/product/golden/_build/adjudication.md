# Larkmoss golden set v2: adjudication of the first readers' labels

2026-12-26. `labels_final.yml` = `labels_1.yml` + `labels_2.yml` + `labels_3.yml` (438 tickets, in that order), with the changes below and nothing else. Each changed ticket's `note` is rewritten to name the decision.

## Counts

13 field changes on 11 tickets.

- four type disagreements: 3 field changes on 3 tickets
- Rule 2.7: 1 field changes on 1 tickets
- damaged on arrival: 4 field changes on 3 tickets
- change an existing order: 0 field changes on 0 tickets
- exchange: 3 field changes on 3 tickets
- inference: 2 field changes on 1 tickets
- pet safety, other animals: 0 field changes on 0 tickets
- second-read disagreements: 0 field changes on 0 tickets

Classes checked with no change needed:

- **change an existing order**: all 25 change, cancel, add-to and swap-before-dispatch tickets were already `order`, `part`, span = "An order can be changed or cancelled until it is dispatched." (with a second group where a second thing is asked; t175 also lists the after-dispatch sentence as an alternative). t166 (hold an order until next week) left as `none`: holding is not a change the general rule names.
- **pet safety, other animals**: n178 (rabbit) already `none`; n179 (a toddler, not an animal) already `none`.
- **Rule 2.7**: n011 and n012 were already `other` with guarantee spans; t002 (two months, out of the guarantee, no claim made) left `other`, `none`.
- **inference, places**: Belfast, Newry and County Down (Northern Ireland), Inverness and Fort William (Scottish Highlands), Shetland, Orkney, Skye, the Outer Hebrides and the Isle of Wight (islands) all already covered by the Northern Ireland/Highlands/islands line; Aberdeen stays mainland.
- **second-read disagreements**: t157 (cracked pot and broken plant stem, no ask) left `damaged`: Rule 2.5 favours the item named first (`returns`), but Rule 2.3's "whatever the customer asks for" and the 48-hour clock make the plant arguably the request to act on first; not confident the first reader is wrong. t132 is fixed under the exchange class.

## Decisions on the four type disagreements

The brief named the pairs as n010 (other vs damaged), n162 (other vs damaged), n175 (other vs damaged), n213 (order vs other). The first readers have n175 = other and n213 = damaged, so the pairs for n175 and n213 appear swapped in the brief (n213 can only be other vs damaged; n175 other vs order). Each was decided from the rules regardless.

- n010: damaged -> **other** (Rule 2.7).
- n162: **damaged** kept (Rule 2.3: buds dropping since it arrived; the care questions do not change the type). Spans changed under the damaged class.
- n175: other -> **order** (Rule 2.1 test: only the order can produce its invoice; cover stays none).
- n213: damaged -> **other** (Rule 2.7).

## Every change

| id | field | from | to | rule |
|---|---|---|---|---|
| n010 | type | damaged | other | Rule 2.7: died three weeks after delivery, guarantee claim |
| n175 | type | other | order | Rule 2.1 test: a VAT invoice for order 4688 cannot be issued without opening that order (as t014, charged twice, in batch 3) |
| n213 | type | damaged | other | Rule 2.7: died three weeks after delivery, replacement asked under the guarantee |
| n148 | type | damaged | other | Rule 2.7: yellowing two weeks after arrival, asks whether the guarantee will replace it; the guarantee group (G2) is already in its spans |
| n162 | answer_spans | [care/christmas-cactus: Buds dropping: a move or a draught while in bud. ; care/christmas-cactus: The ASPCA Animal Poison Control Center lists the...] | [handbook: If a plant arrives damaged, email us within 48 h... ; care/christmas-cactus: Buds dropping: a move or a draught while in bud. ; care/christmas-cactus: The ASPCA Animal Poison Control Center lists the...] | Rule 2.3 + Rule 6.3: kept damaged (bud drop since arrival); damage-rule group added before its two care groups, both of which the email asks |
| t039 | answer_spans | [care/peace-lily: It droops dramatically when thirsty and recovers...] | [handbook: If a plant arrives damaged, email us within 48 h...] | Rule 2.3 + Rule 6.1: the email asks nothing about why it droops, so the care sentence is not a group; the damage rule answers it |
| t055 | cover | none | part | Rule 2.3: the damage rule answers the arrival claim for any plant; the watering question has no lavender guide |
| t055 | answer_spans | null | [handbook: If a plant arrives damaged, email us within 48 h...] | Rule 6.1: the damage rule's sentences |
| t132 | cover | all | part | Rule 6 / exchange class: returns answered, the swap itself is not in the documents |
| t097 | cover | all | part | Rule 6 / exchange class: returns answered, the exchange itself is not in the documents |
| t064 | cover | all | part | Rule 6 / exchange class: returns answered, the swap itself is not in the documents |
| n091 | cover | all | none | inference class: the documents never call the jade plant a succulent, so the self-watering pot's 'not for succulents' does not cover it |
| n091 | answer_spans | [products/self-watering-pot: Not for succulents, cacti or orchids.] | null | Rule 6.4: cover none, spans null |

## Rules 2.8-2.9

2026-12-26, after Rules 2.8 (seven days separate 2.3 from 2.7) and 2.9 (2.1 first, then 2.3, then 2.5) were added. I re-checked every ticket the two rules could touch: guarantee and settling tickets, payment or collection on one order, and plant-plus-pot or plant-plus-other-request emails. **0 field changes.** Every ticket the rules now decide already carries the decided label in `labels_final.yml`, either from the first readers or from the changes above.

- **Rule 2.8, damaged (arrived unwell, or went wrong within seven days):** n009 stays `damaged`. It was delivered nine days ago, and the leaf drop is described as daily, which reads as running since delivery. Its spans already hold the settling sentence that 2.8 names. Also unchanged: d18 (five days), t120 (one day), t020 (this week), n162 (buds dropping since arrival) and t039, all `damaged`. None of them makes a claim that the plant arrived well and went wrong later.
- **Rule 2.8, other (arrived well, went wrong after seven days):** n148 (yellowing that started at about two weeks) is already `other`, from the Rule 2.7 change above. n010, n213 and n011 (three weeks or a few weeks) are already `other`. n012 (asked before buying) and t002 (two months) are already `other`.
- **Rule 2.9, 2.1 first:** n175 (an invoice for one order) is already `order` from the change above. t014 (charged twice on one order) and n033 (a collection order that needs looking up) were already `order`. Left as they are, because the shop's rules answer them without opening a purchase:
  - n015, n013, n014 and n216: refund method, timing and delivery charge (Refunds section).
  - n026 and n220: resending a gift card email ("we can send it again").
  - n180: cancelling a gift card. The question is about policy, and it stays `other`, `none`.
- **Rule 2.9, 2.3 before 2.5:** t157 (a cracked pot and a plant with a broken stem) is decided `damaged`. That is the first reader's label, so nothing changes, and the second-read disagreement is now settled for the first reader. t035 (damaged plus a change of mind), n207 (damaged plus a meter question) and n143 (damaged plus delivery charge) are already `damaged`. t049 (smashed pot, plant fine) stays `returns`: no plant is damaged.
