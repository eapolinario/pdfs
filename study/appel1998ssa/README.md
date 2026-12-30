# SSA is Functional Programming

Andrew W. Appel, 1998 · 4 pp.

- PDF: [`files/appel1998ssa.pdf`](../../files/appel1998ssa.pdf)
- Source: <https://bernsteinbear.com/assets/img/appel-basic-block-arguments.pdf>
- Published in: *SIGPLAN Notices* 33(4), pp. 17–20

This short essay makes one argument: **SSA and functional intermediate representations are not unrelated techniques**. SSA gives an imperative control-flow graph a functional structure—one definition per name, a merge operation at joins, and lexical nesting that encodes which definitions can reach which uses.

## Notes

| Note | Covers |
| --- | --- |
| [1. SSA and def-use chains](1-ssa-and-def-use-chains.md) | The motivation for SSA, single assignment, φ nodes, and the “right number of names” |
| [2. From CFG blocks to nested functions](2-cfg-blocks-to-nested-functions.md) | How Appel turns a control-flow graph into mutually recursive functions and nested scope |
| [3. Dominance frontiers and the two-way lesson](3-dominance-frontiers-and-lessons.md) | Optimal φ placement, efficient use/definition links, and what each community can learn from the other |

## Recommended reading path

1. Start with the **small data-flow problem** on p. 17: def-use chains become dense when a variable has many definitions and many uses.
2. Read the conversion of the loop example on pp. 17–18. Do not try to memorize every label; first ask what each φ function *merges*.
3. Follow the φ-to-function correspondence on p. 18. A φ's left-hand name corresponds to a function parameter, and each right-hand argument corresponds to a call argument.
4. Try the [φ-to-block-arguments lab](assignment/README.md): translate the merges in a small loop into arguments on its entry and back edges, then run it.
5. Read the dominance-frontier rule on p. 19, then use the last few paragraphs to revisit why graph notation and lexical scope are both useful.

## The shape of the argument

```mermaid
flowchart LR
    CFG["Imperative CFG"] --> Single["Split names and add φ nodes"]
    Single --> Dominance["Place φ nodes at dominance frontiers"]
    Dominance --> SSA["SSA form"]
    SSA --> DUse["Direct definition/use links"]
    SSA --> Nested["Nested functional program"]
    DUse --> Optim["Faster optimizations"]
    Nested --> Scope["Lexically scoped variables"]
```

The key conversion is bidirectional in spirit:

| SSA idea | Functional-programming idea |
| --- | --- |
| Basic block | Function or mutually recursive function body |
| φ argument | Call argument carrying a value along a control-flow edge |
| φ result / left-hand name | Formal parameter in the corresponding function |
| Non-local variable | Variable available through nested scope, so no extra φ or parameter is needed |

## Open questions

- [ ] What is the clearest first implementation of the dominance-frontier rule for a reader without a compiler textbook?
- [ ] For an SSA program, when does splitting a variable improve optimization beyond merely making def-use links sparse?
- [ ] Where is the correspondence exact, and where is it only a structural analogy because φ nodes are not actual functions?
- [ ] How does the nested-functional view change for loop headers and irreducible control flow?
- [ ] The paper says arrays require dependence analysis rather than the scalar treatment. What specific array facts would need to be preserved in SSA-like form?
