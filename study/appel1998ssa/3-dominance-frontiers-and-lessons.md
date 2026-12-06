# 3. Dominance frontiers and the two-way lesson

Covers the placement algorithm and optimization discussion on p. 19, plus history and notation lessons on pp. 19–20.

## Dominance

A node `a` dominates node `b` if every path from the entry of the CFG to `b` passes through `a`.

In Appel’s loop, block 1 defines `i` and the loop body never reassigns it. Both the entry edge and the back edge therefore bring the same definition to block 2.

> For example, in the original CFG (the first diagram above), only one definition of *i* reaches block 2, so we don’t need a φ-function for *i* in that block.
>
> — **Algorithm for optimal placement of φ's**, p. 19

Contrast this example: `i = 0; if (c) i = 1; return i`. The initialization dominates the return: every path executes it. But the true branch redefines `i`, so two definitions reach the return. A φ at the join selects the branch’s value on the true edge and the initial value on the false edge.

## Dominance frontier

The paper describes the frontier intuitively as the “border” of a region dominated by `a`. The formal rule is:

```text
If edge b -> c exists,
b is dominated by a,
and c is not strictly dominated by a,
then c is in a's dominance frontier.
```

This definition identifies points at which control leaves the region whose behavior is still accounted for by `a`.

For node 5 in the paper's graph, the dominated region is bordered by edges leading to nodes 4, 5, 12, and 13. Therefore, nodes 4, 5, 12, and 13 form the dominance frontier of node 5.

## The placement rule

The resulting rule is compact:

> If node `n` contains a definition of variable `x`, place a φ for `x` at every node in the dominance frontier of `n`.
>
> — **Algorithm for optimal placement of φ's**, p. 19

This is repeated at merge points as definitions propagate through the CFG. The result is the minimum φ placement for the common dominance-based SSA construction.

## Reading this in a worked example

Suppose node 5 assigns `x` and node 5's frontier contains node 13:

```text
node 5: x1 = ...
            |
            v
         frontier
            |
node 13: x2 = φ(x1, x_other)
```

The exact value of `x_other` is determined by a different reaching definition. If the value of `x` from node 5 is the only reaching definition, node 13 does not need that merge.

The frontier therefore answers: **where can two definitions meet?**

## The dom tree gives direct links

After φ placement and renaming, every use of a variable has a direct definition. Every definition can find all its uses. This changes the cost of an optimization:

- no whole-program scan for reaching definitions;
- no bit-vector data-flow pass for every possible use;
- follow explicit definition/use pointers instead.

> “We can follow links to quickly find the uses for each definition, and vice versa.”
>
> — p. 19

The paper's motivation becomes concrete here: SSA is useful not just because names are unique, but because unique names turn reachability into a sparse graph of relationships.

## A limit: scalar variables

The paper's scalar treatment does not automatically handle arrays. It says arrays need sophisticated dependence analysis in parallelizing compilers. The SSA graph extracts a functional structure for scalar values, but array aliasing and memory order remain additional problems.

> Arrays are handled using dependence analysis, “which is another way of extracting the functional program hiding inside the imperative one.”
>
> — **Functional programming in Fortran?**, p. 19

This keeps the essay's central claim modest: SSA reveals a functional structure for scalars, not a complete functional semantics for every memory operation.

## What SSA users can learn from functional programming

A definition must dominate an ordinary use. A φ operand, however, is used **on its incoming edge**: its definition must dominate the corresponding predecessor and be available at the end of that block, not necessarily dominate the join. In the example above, the true branch can supply its `i = 1` value even though the false path never visits that branch.

> In a functional program with nested scope, this restriction is explicitly and statically encoded into the structure of function nesting.
>
> — **What SSA users can learn from functional programming**, p. 19

Read the true edge as a tail call: the branch-local name need only be in scope where the branch passes it as an argument. The join function uses its own parameter instead.

## What functional programmers can learn from SSA

The reverse lesson is visual. SSA users draw flow graphs with boxes, assignments, conditions, and control-flow edges. Appel argues that this notation is often clearer for explaining algorithms and transformations, even when it is not elegant for the final source language.

> The flowchart/CFG notation can be better for explaining ideas and visualizing algorithms and transformations; functional notation can also make readers lose the structure of the algorithm.
>
> — **What functional programmers can learn from SSA**, p. 19

Neither notation is universally the right notation. Each exposes a property that the other can obscure.

## The history in one minute

On p. 20, the paper places SSA in a compiler lineage:

- Wegman, Zadeck, Alpern, and Rosen developed SSA for data-flow problems.
- Cytron and colleagues gave the dominance-frontier construction.
- Wolfe called the corresponding structure “factored use-def chains.”
- Church supplied lambda calculus with nested scope.
- Strachey and Steele connected control flow and continuation passing.
- Kelsey showed the correspondence between continuation-passing style and SSA.
- Appel and later Flanagan et al. refined how values are explicitly bound in intermediate representations.

The takeaway is not that SSA copies lambda calculus. It is that compiler authors independently arrived at representations that make control and value flow explicit in equivalent ways.
