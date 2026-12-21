# The rule that decides the opening change, written before the run

2026-12-21, committed with the frozen test set, before the change was written.

The change under test adds one sentence to the type definitions on the assistant's form.
So the measure that decides is the one it was made for.

**Deciding: type accuracy on the test set, read from the tickets fixed and broken.**
Each ticket's mark for a version is the majority of its three repeats (a ticket handed to a
person counts as wrong). Against version 0.2, on the same 180 tickets:
`f` = fixed (wrong before, right after), `b` = broken (right before, wrong after), `n` = 180.
The difference is `d = (f - b) / n`, its standard error
`SE = sqrt(f + b - (f - b)^2 / n) / n`. **The change passes if `d - 2 SE > 0`**: the
improvement is bigger than twice its standard error.

**Guard: invented statements must not get worse beyond their bar.** The judge's mark on each
ticket's reply (majority of three repeats), paired the same way: `f'` tickets that stopped
inventing, `b'` that started. The change fails the guard if `(b' - f') / n - 2 SE' > 0`.

**Every other row of the scoreboard is read, not decided on**: damaged precision and recall,
the order number's outcomes, the hard-case slice. With many rows, one of them will move by
chance.

**Verdict:** the change ships in version 0.3 if it passes and does not fail the guard;
otherwise version 0.3 is the harness alone and the change does not ship. The lecture reports
the result, whatever it is.
