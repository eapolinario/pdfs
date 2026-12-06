# 2. From CFG blocks to nested functions

Covers the loop conversion and function correspondence on p. 18.

## Appel's first translation

After renaming variables and adding φ nodes, the paper observes that the CFG can also be viewed as a set of mutually recursive functions. Each basic block becomes a function, and every control-flow edge becomes a function call.

The outer loop is the same idea expressed in two notations:

```text
CFG                         Functional form
block 2                     function f2(i2, j2, k2)
edge 2 -> 3                 call f3(i2, j2, k2)
edge 2 -> 4                 call f4(i2, j2, k2)
φ merges entering values     formal parameters receive those values
```

This is not merely diagram replacement. It makes the data that crosses an edge explicit as arguments.

## The correspondence between φ nodes and calls

Compare one φ assignment with one function declaration:

```text
j2 = φ(j7, j1)

function f2(..., j2, ...) = ...
```

The left-hand side of the φ is the formal parameter of the corresponding function. Each argument on the right of the φ is an actual argument in a call to that function.

> “The left-hand side of the φ assignment is the formal parameter of the corresponding function; and each right-hand side argument of the φ assignment is the actual parameter of some call to the corresponding function.”
>
> — p. 18

A φ is therefore a merge *plus* a parameter boundary in the functional view:

| SSA structure | Functional structure |
| --- | --- |
| One basic block | One function body |
| Incoming control-flow edge | One call to the block function |
| φ left-hand side | The function's formal parameter |
| φ right-hand argument | An actual argument in a call |

## Why the translation works

A basic block ends at a branch or return. Converting that block to a function makes the branch a call to the selected successor function. The successor receives the values that flow over that edge.

For the loop example, the entry block can call `f2` with the initial values:

```text
let i1 = 1, j1 = 1, k1 = 0
in f2(i1, j1, k1)
```

Then `f2` evaluates the loop condition and calls either a body block or the exit block:

```text
function f2(i2, j2, k2) =
    if k2 < 100 then f3(i2, j2, k2)
                 else f4(i2, j2, k2)
```

The exact numbering and body names are less important than the invariant: **all data carried across a CFG edge is carried through a call parameter**.

## Nested scope improves the crude form

The paper first produces a crude program in which every block can receive every live value. It is correct but has too many variables and useless copies. The alternative is to nest functions so inner functions can use variables from outer scope rather than receiving every value as an argument.

> “We can express this functional program in a nicer way using the idea of nested scope. Then the inner-nested functions won't all need so many parameters; they can use non-local variables from the functions in which they are nested.”
>
> — p. 18

For example, the nested form can carry `i1`, `j1`, and `k1` through lexical scope instead of spelling every one at every boundary. The main reason to seek the best nesting is to eliminate unnecessary argument passing.

## A compact reading rule

When encountering a φ on p. 18, ask three questions:

1. **Which block does the value reach?** That block corresponds to a function.
2. **Which predecessors call that block?** They correspond to actual arguments.
3. **Can nested scope supply the value instead?** If so, the value may be a non-local variable and need no parameter.

## The answer to the crude naming problem

At the end of p. 18, Appel points out that the SSA version with minimal φ placement corresponds directly to the nested functional program:

- a function corresponds to a CFG block;
- a parameter corresponds to a variable or φ result;
- a non-local reference replaces a φ that would otherwise carry an unchanged value.

This leads to the central equivalence on p. 18:

> **The algorithm for finding the best functional nesting is the algorithm for converting the control-flow graph to SSA form.**

## Why this matters

The graph and functional views expose different properties:

- CFGs make control edges and merge points visible.
- Nested functions make lexical scope and unavailable names visible.
- SSA uses φ nodes to make the former look similar to the latter.

The conversion is also a way to see why a φ is not added arbitrarily: it corresponds to a real parameter boundary in the functional representation.
