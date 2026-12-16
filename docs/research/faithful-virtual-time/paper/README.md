# A guide to the proofs

[Read the paper](article.md) · [Print version](report.pdf) · [Try the examples](companion/companion.html) · [Field guide](companion/guide.md)

A virtual run can match the output of a reference run by using information that arrived too late to help the original program. The proofs separate the information retained by a clock, the service a driver permits and the time at which a program must commit.

| Question | Start here | Evidence |
| --- | --- | --- |
| Which histories have identical futures? | [Serial histories and completed steps](histories.md) | Article §§4–5 |
| Which callbacks can run, and when can a client cancel them? | [Order](orders.md) and [service calendars](calendar.md) | [Boundary cases](../reproduction/theory/49/boundaries.txt) |
| How many copies identify the hidden state? | [Identification](identification.md) and [earlier models of search](literature.md) | [Minimax check](../reproduction/math/README.md) |
| Can a choice be matched before the input is known? | [Online matching](choices.md), [counting](classes.md), [short witnesses](sharp.md) and [hardness](complexity.md) | [Stored zero](zero.md) and [moving one opportunity](public45.md) |
| What happened with the JavaScript client? | [The 110 ms reply](request.md) | [Scripted trace](../reproduction/clock/request.txt) |
| What survived comparison with simpler methods? | [Study design and limitations](evidence.md) | [Challenge](../reproduction/challenge/README.md) and [seven methods](../reproduction/methods/README.md) |

## Where does the serial model end?

In the serial experiment the tester can move a source, observe it and dispatch a callback separately. A controller may read a source while scheduling a wake. This extra read can change the order of two callbacks.

At active and wall time zero, ask for W at wall time 1. At (1, 0), either look or omit the look. Insert a zero delay D and serve at (1, 1). In the model W wins a tie on its original ticket if the look was omitted. A look moves W to a fresh ticket behind D. In both wall-capable controllers the act of registering D already polls the wall after insertion. D wins either way. The [ordering checks](../reproduction/clock/precision.txt) cover both profiles. In the paper’s opening both jobs are registered before the disputed call.

The [reproduction guide](../reproduction/README.md) identifies which computations travel with this edition. The study descriptions also report historical measurements. The numbers from those measurements should travel with their original conditions.
