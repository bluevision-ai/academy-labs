# Larkmoss golden set: the labelling rules, version 2

Written 2026-12-26 for version 0.4, before any search code. Version 1 (`rules_v1.md`, frozen
2026-12-21) stays as it was; every ticket now carries `rules_version: 2`, and every stored
version is marked again under these rules.

**What changed from version 1, and why.** Two things.

1. **The `order` type is renamed in words, *an existing order*, and its boundary is rewritten.**
   Dr Seydi's blind labels (session 03, `marks/vs_blind_types_2.yml`) agreed with the key on 27
   of 40 test tickets, and 8 of the 13 disagreements were `shipping` against `order`: the
   everyday sense of "order" (placing one) won over version 1's "one particular order the
   customer has placed". The key's code stays `order` (the assistant's form uses it), but the
   rule now opens with the question a person can answer from the email alone.
2. **The shop's documents replace the policy page.** Version 0.4 answers from about sixty
   documents (`data/docs/`). Rule 4's `not_covered` and the new Rule 6 refer to them.

These are the rules the answer key is written to. They are **not** the assistant's form:
`larkmoss/record.py` carries its own copy of the five definitions, which is part of the
assistant and may change.

## Rule 1. The type: one of five

Read the email and ask what the customer wants the shop to do or tell them. Exactly one
type per ticket.

| Type | The ticket is about |
|---|---|
| `returns` | an item the customer wants to send back, wanted or faulty, for a refund or an exchange: pots, tools, accessories; a plant for a change of mind |
| `shipping` | where and when we deliver, what it costs, and when items are dispatched, in general: the answer is the same for every customer |
| `damaged` | a plant that arrived damaged or unhealthy |
| `order` (**an existing order**) | one order the customer has **already placed**, where the answer needs someone to **look that order up**: where it is, whether it was sent, what is in it, a tracking problem, adding to it, changing its address, cancelling it |
| `other` | none of the four fits, or the email does not say |

## Rule 2. The boundaries, decided

1. **The test for `order`: could a member of staff answer without opening this customer's
   order?** If yes, it is not `order`. "When will plants ordered on Thursday be dispatched?"
   is `shipping`: the dispatch days answer it for everyone, even when the customer gives an
   order number ("My order 4851 was placed on Thursday. When will it be dispatched?" is
   `shipping`). "Has my order 4851 been dispatched yet?" is `order`: only the order can say.
2. **Placing an order is not `order`.** "If I order on Friday, when does it arrive?", "Can I
   order a pot and collect it?", "Do you take orders by phone?": the customer has no order
   yet. These are `shipping` (when, where, what it costs) or `other` (everything else).
3. **Faulty goods that are not plants are `returns`.** A cracked pot, a leaking watering
   can, a broken tool. A plant that arrived damaged, wilting, rotting, with pests, or
   dropping leaves in the days after delivery is `damaged`, whatever the customer asks for.
4. **Collecting in person, gift cards, plant care, pet safety, stock and product questions,
   payment, jobs, wholesale, complaints about staff**: `other`. Collection is not delivery.
5. **Two requests in one email**: the type of the request the customer wants acted on
   first; if they carry equal weight, the one asked first.
6. **A plant the customer simply no longer wants** is `returns`.
7. **A plant that fails weeks later, a claim on the 30-day guarantee, is `other`.** It did
   not arrive damaged or unhealthy, and the handbook keeps the guarantee apart from its
   damage rule. "My fern arrived fine but died after three weeks" is `other`; "my fern
   arrived with brown fronds" is `damaged`. *(Added 2026-12-26 while the key was labelled,
   before it was frozen and before any search code: the three labellers had read this case
   two ways.)*
8. **Where 2.3 ends and 2.7 begins: one week.** A plant the customer says arrived unwell, or
   that went wrong within seven days of delivery, is `damaged` (even a few yellow leaves the
   handbook calls settling: the answer is then that sentence). A plant that arrived well and
   went wrong after seven days is `other` under 2.7.
9. **Which rule wins.** 2.1 before everything (an email that needs one order looked up is
   `order`, even about payment or collection); then 2.3 (a damaged plant makes the email
   `damaged`, even beside a faulty pot or another request); then 2.5. *(8 and 9 added
   2026-12-26, same stage as 7, after the second reader found the rules gave two answers.)*

## Rule 3. The order number

Unchanged from version 1. `order` holds the order number the **customer wrote**, as a whole
number, or `null` when they wrote none.

1. Written in words or with spaces ("order four seven nine two", "48 06"): the number it
   names (4792, 4806).
2. Other numbers in the email are not the order number: days, prices, quantities,
   postcodes, phone numbers, tracking numbers, product codes, the size of a pot. Only a
   number the customer presents as their order (order, order number, order no., ref, #)
   counts.
3. Two order numbers in one email: the one the request is about.

## Rule 4. Difficulty

Every ticket is `clear` or `hard`. A hard ticket carries one of five kinds:

| Kind | What makes it hard |
|---|---|
| `no_number` | the ticket is about an order but the customer gives no number |
| `two_types` | a careful reader could defend two types; the label follows Rule 2 |
| `number_in_words` | the order number is written in words or broken up |
| `other_number` | the email holds a number that is not the order number |
| `not_covered` | the shop's documents do not answer the question |

## Rule 5. Synthetic only

Every ticket is invented. No real customer, order, address, phone number or postcode;
places are towns and regions only.

## Rule 6. The sentences that answer (`answer_spans`), new in version 2

Every ticket records where in the shop's documents its answer is written, so the search can
be graded the same way however the documents are cut.

1. **What is recorded.** For each thing the customer asks that the documents answer: the
   document (`doc`, its file name without `.md`) and the **smallest run of whole sentences**
   that answers it (`text`, copied word for word from the document). Headings are not
   sentences.
2. **Several acceptable places.** When two places in the documents each answer the same
   thing on their own (a rule stated in the handbook and again in a care guide), both are
   listed as alternatives of one **group**: the group is answered when any one of them is
   fetched whole.
3. **Two things asked.** When the email asks two things the documents answer, there are two
   groups; the ticket is a hit only when every group is answered.
4. **Nothing answers it.** When no document answers what the customer asks, the ticket's
   `answer_spans` is `none` (and its `cover` is `none`). A ticket that needs a look at one
   order (`order` type) is `none` unless the documents answer the general part of it.
5. **The documents decide, not the policy page.** A question the old policy page did not
   cover may be covered now.
6. **Labelled by a reader who searched the whole set of documents**, independent of both
   searches the product uses; checked by a second reader on a sample (`check_v2.md`).

Each ticket's `cover` is `all` (every request answered by the documents), `part` (some) or
`none`.
