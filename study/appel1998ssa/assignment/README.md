# Lab: turn φ nodes into block arguments

Read [the note on blocks as functions](../2-cfg-blocks-to-nested-functions.md)
alongside p. 18 of [Appel’s paper](../../../files/appel1998ssa.pdf). Then write
one Python function: `lower_phis` in [`lower.py`](lower.py). The input already
has φ nodes. Your job is to move the choice of value from the start of a block
to the edges that enter it. No parser, dominance analysis, or φ placement needed.

## Start here

From the repository root:

```sh
cd study/appel1998ssa/assignment
uv run test_assignment.py InterpreterTests -v  # should pass immediately
uv run test_assignment.py LoweringTests -v     # initially reports NotImplementedError
```

The lab has no third-party dependencies. [`ir.py`](ir.py) defines the data
structures and provides `run(program, *inputs)` for executing your **output**.
[`examples.py`](examples.py) contains the loop below and a diamond-shaped CFG.
The notation below is for tracing by hand; the inputs are Python objects.

## Trace one trip around the loop

This example is the lab’s, not Appel’s. For nonnegative `n`, it swaps `a` and
`b` exactly `n` times and returns `a`.

```text
entry(n): jump loop
loop:
    a = φ(entry: 2, body: b)
    b = φ(entry: 7, body: a)
    k = φ(entry: n, body: next)
    if k == 0 then jump done else jump body
body:
    next = k - 1
    jump loop
done:
    return a
```

Cover up the `body` inputs and read down the φ nodes: the first jump becomes
`loop(2, 7, n)`. Now cover up the `entry` inputs: the back edge becomes
`loop(b, a, next)`. Both jumps target the same block, `loop(a, b, k)`. Each
argument is read **before** any parameter is rebound, just like a function
call. Trace `n = 2` on paper; you should visit `loop` three times.

## Translation contract

- Return a new program. Keep the labels, arithmetic, branch conditions,
  returns, and `entry` parameters. Don’t mutate the input.
- In each destination block, replace its φ nodes with parameters **in φ list
  order**. A block with no φ nodes gains no parameters.
- For every `Edge` (a jump or either arm of an `IfZero`), supply one argument
  per destination φ. Look up the argument by the **source block’s label**;
  the order of entries in a φ’s `incoming` dictionary has no meaning.

Assume valid inputs: names are unique at their definition sites, only `entry`
has initial parameters, `entry` has no predecessors or φ nodes, and incoming
maps contain exactly the predecessor labels. All input edges start without
arguments. You needn’t validate or optimize the program. If helpful,
`dataclasses.replace` copies a block or edge with just the fields you change.

## Check your work

Run `uv run test_assignment.py -v` to check the interpreter and your translation
together. The loop should return `2, 7, 2` for `n = 0, 1, 2`. The diamond uses
two φ nodes whose incoming maps list the same edges in opposite orders; check
both paths. The final lowering case puts arguments on conditional edges, not
just unconditional jumps.

To finish, explain in two or three sentences why `done` can read `a` without
taking a parameter. First answer in graph terms: which block must every path
to `done` pass through? Then imagine `done` as a function nested inside
`loop`: which binding is in scope? As a second check, explain why replacing
`loop(b, a, next)` with sequential assignments `a = b; b = a` breaks the swap.
