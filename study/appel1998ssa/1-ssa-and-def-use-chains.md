# 1. SSA and def-use chains

Covers the opening **“SSA form”** discussion on p. 17 and the first CFG-to-SSA example on pp. 17–18.

## The problem: finding who used a definition

A def-use chain is a data structure that records which uses refer to which definitions of a variable. It is useful, but a variable that has `N` definitions and `M` uses can require `N × M` pointers.

> “But when a variable has N definitions and M uses, we might need N • M pointers to connect them.”
>
> — **SSA form**, p. 17

A definition/use graph may be simple in a straight-line program, but it becomes dense when names are reused in branches and loops.

## Two independent motivations

The paper gives SSA two jobs:

1. **Sparse def-use information:** keep each defined name tied to direct uses rather than scanning the whole program.
2. **The right number of names:** distinguish unrelated roles of one source-level variable.

> The designers of SSA form were concerned with “getting the right number of names:” a variable may be used for two unrelated purposes in the same procedure, and optimization improves if it is split into `i1` and `i2`.
>
> — **SSA form**, p. 17

This second point is important. SSA is not merely a renaming trick for register allocation: splitting a variable exposes the separate live values that the original name had hidden.

## What “single assignment” means here

In SSA, each variable has only one definition in the program text. A variable assigned inside a loop is still single-assignment because the assignment is static; the same name is not dynamically executed only once.

```text
Original                     SSA
b = a - 1                    b1 = a1 - 1
a = y + b                    a2 = y + b1
b = x + y                    b2 = x + y
a = a + b                    a3 = a2 + b2
```

The names expose a fact that the original code obscures: the two uses of `a` refer to different values, and the later `b` does not refer to the earlier `b`.

This is the paper's illustrative renaming on p. 17. The exact names differ across compiler implementations, but the invariant is the same:

> **One name has one definition.**

## Why straight-line renaming is not enough

At a branch or loop join, one name may reach the join from multiple predecessors. Those values must be merged explicitly.

> In SSA form this is done with a notational trick, the φ-function. In a node with two incoming edges, `j2 = φ(j7, j1)` has the value `j7` if control arrived on one edge and `j1` if it arrived on the other.
>
> — **SSA form**, p. 17

The φ is not a normal runtime operation that “decides” the value. It is an intermediate-language marker: the predecessor path selects the corresponding incoming value.

```text
       j7 = ...         j1 = ...
             \         /
              \       /
               j2 = φ(j7, j1)
```

Once the predecessor is known, the choice of incoming value is known too.

## A simple worked reading of the loop

The paper starts with this loop:

```text
i = 1
j = 1
k = 0
while k < 100
    if j < 20
        j = i
        k = k + 1
    else
        j = k
        k = k + 2
return j
```

The loop's CFG has joins and back edges. A crude conversion could give every variable a fresh name at every block boundary and put φ nodes everywhere. The paper's own result calls that too expensive:

> “Yuck! This isn't ‘the right number of names!’ There are too many variables and useless copies.”
>
> — p. 18

SSA construction needs both φ placement and renaming. At the loop header, renaming the initial `k` and the updated `k` gives them distinct names, but neither name alone works in the loop test: the first visit uses the initial value and subsequent visits use the updated one. A φ at the header gives the test one name for the value supplied by the incoming edge.

## Reading the first diagram

Read the CFG vertically from entry to merge points, and read each φ as a sentence:

- `j2 = φ(j7, j1)` means two possible reaching definitions of `j` meet at block 2.
- `k2 = φ(k7, k1)` means the loop-carried and entry values of `k` meet there.

The useful invariant is: **a use of a name can only refer to one definition**, and the φ makes the choice of definition depend on the control-flow edge.

## The payoff

Once SSA is built, the paper replaces broad def-use data-flow searches with direct links between the definition and every use. The optimization machinery can then follow pointers rather than recompute where every value flows.

> Once SSA exists, one can make linked structures connecting every use to its definition and every definition to all its uses, then run optimization algorithms by following links instead of using costly bit-vector data-flow analysis.
>
> — **Algorithm for optimal placement of φ's**, p. 19
