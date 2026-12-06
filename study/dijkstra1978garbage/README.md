# On-the-Fly Garbage Collection

Edsger W. Dijkstra, Leslie Lamport, A. J. Martin, C. S. Scholten,
and E. F. M. Steffens, 1978 · 10 pp.

- PDF: [`files/dijkstra1978garbage.pdf`](../../files/dijkstra1978garbage.pdf)
- Source: <https://lamport.azurewebsites.net/pubs/garbage.pdf>

The paper presents a concurrent, fine-grained garbage collector. It models the
heap as a directed graph, with an application process called the **mutator**
changing edges and a separate **collector** identifying unreachable nodes. Its
central solution is a tri-color marking algorithm: roots start gray, the
collector finishes gray nodes and shades their successors, and nodes left white
are considered garbage.

## The heap as a graph

Each heap node may have a left successor and a right successor. A fixed set of
nodes is the roots. A node is reachable when a directed path leads from a root
to it. All other nodes are garbage.

```mermaid
flowchart LR
    Root --> A
    A --> C
    A --> B
    X["X: unreachable garbage"]
```

The mutator can create, remove, or redirect edges. The collector cannot stop
the mutator, or it would lose the on-the-fly property.

## The three node colors

| Color | Meaning | Collector interpretation |
| --- | --- | --- |
| White | Not yet proved reachable | Candidate for garbage |
| Gray | Reachable, but successors are unfinished | Work still to process |
| Black | Reachable, and known successors were processed | Finished for this cycle |

The transition rule is:

```mermaid
stateDiagram-v2
    White --> Gray: root or mutator/collector shades it
    Gray --> Black: collector scans node and successors
    Black --> White: appending phase resets it
```

During marking, white nodes are not allowed to become reachable and remain
unnoticed. The collector's invariant is that no black node is allowed to point
to a white node. If that edge appeared, `white -> gray` shading would move the
target into the gray set first.

This follows the paper's P1 invariant and the later fine-grained refinements
P2/P3 in Sections 4–6, pages 969–973.

## Exact collector steps

A collection cycle has a marking phase followed by an appending phase. At the
start of marking, there are no black nodes.

### 1. Shade every root

For every root:

```mermaid
flowchart LR
    W["Root: white"] -->|"shade"| G["Root: gray"]
```

Roots are reachable by definition, so a white root is not a valid part of the
final state. Gray means "reachable, but not finished".

### 2. Select a gray node

The collector repeatedly scans nodes. For a selected gray node `i`, it performs
the fine-grained operations:

```mermaid
flowchart TD
    I["Gray node i"] --> L["C1.1 Read i.left_successor"]
    L --> LS["C1.2 Shade left successor"]
    LS --> R["C1.3 Read i.right_successor"]
    R --> RS["C1.4 Shade right successor"]
    RS --> B["C1.5 Make i black"]
```

These operations are drawn separately because, in the paper, the collector and
mutator may interleave between each one. Section 6 describes these as atomic
operations on page 973.

The sequence can be drawn as:

```mermaid
sequenceDiagram
    participant C as Collector
    participant I as Gray node i
    participant L as Left successor
    participant R as Right successor
    C->>I: C1.1 Read left successor
    C->>L: C1.2 Shade successor
    C->>I: C1.3 Read right successor
    C->>R: C1.4 Shade successor
    C->>I: C1.5 Make i black
```

After `C1.5`, node `i` is finished. Its known successors are gray or black.

### 3. Repeat until no gray node remains

The collector scans repeatedly until a complete pass finds no gray node.

```mermaid
flowchart TD
    S["Any gray nodes remain?"] -->|"yes"| I["Select gray node i"]
    I --> Read["Read and shade successors"]
    Read --> Black["Make i black"]
    Black --> S
    S -->|"no"| Done["Marking phase complete"]
```

A gray node is only gray for the time needed to reach its successors. Once it
becomes black, the collector does not revisit it merely because an edge is
added from that node later; the mutator write barrier handles that case.

At successful marking completion:

```mermaid
flowchart LR
    End["Marking result"] --> Reach["Reachable nodes are black"]
    End --> Gray["No gray nodes remain"]
    End --> Garbage["Unreachable nodes remain white"]
```

### 4. Inspect every node for appending

The appending phase is a linear pass. It reads every node in fixed order:

```mermaid
flowchart TD
    N["Inspect node i"] --> C{"Node color?"}
    C -->|"white"| F["Append i to free list"]
    F --> E["Remove i's outgoing edges"]
    C -->|"black"| W["Reset i to white"]
    E --> Next["Next node"]
    W --> Next
```

The paper presents this as the collector's only modification of graph shape:
appending a garbage node. Resetting black nodes to white changes node
attributes, not graph structure. Section 4 gives this coarse-grained form on
page 970, and the fine-grained result retains the two-phase structure.

## Exact mutator write-barrier steps

The mutator is the application. It does not need a stop-the-world mark phase,
but it cannot silently introduce an edge to an unknown-white node.

The fine-grained mutator operations are:

```mermaid
flowchart LR
    M21["M2.1 Shade previous target"] --> M22["M2.2 Redirect edge"]
    M22 --> Target["Target becomes reachable"]
```

The interleaving for one edge change is:

```mermaid
sequenceDiagram
    participant M as Mutator
    participant T as Target
    participant S as Source
    M->>T: M2.1 Shade target
    M->>S: M2.2 Redirect outgoing edge
    S->>T: Source now points to target
```

The shade operation is intentionally independent of the edge source:

```mermaid
flowchart TD
    T["Target color"] --> W{"White?"}
    T --> G{"Gray?"}
    T --> B{"Black?"}
    W -->|"yes"| WG["White -> Gray"]
    G -->|"yes"| GG["Keep Gray"]
    B -->|"yes"| BB["Keep Black"]
```

Shading is enough to make the target reachable for marking purposes, but it
does not prove anything about its outgoing successors. It stays gray until the
collector scans it.

## Why the write barrier is necessary

The A/B/C counterexample explains it. `A` and `B` are permanently reachable;
`C` is reachable through a changing edge.

```mermaid
flowchart LR
    A["A"] --> C["C"]
    B["B"] -. initially no edge .-> C
    A -. mutator removes edge .-> C
    B --> C
```

A collector that reads `A` and `B` at separate moments can miss `C`:

```mermaid
sequenceDiagram
    participant C as Collector
    participant A as Node A
    participant B as Node B
    participant X as Node C
    C->>A: Examine A
    Note over C,X: C appears reachable only through B
    C->>B: Examine B
    Note over C,X: C appears reachable only through A
    Note over C,X: C may alternate and evade an uncoordinated scan
```

The reverse-A/B alternation can therefore keep `C` reachable while neither
edge is seen in a position the collector considers inspectable. Shading each
new edge target makes `C` gray, preserving it for collection scanning.

The paper makes this counterexample explicit on pages 969–970. Section 6 and
its P2/P3 invariants show how the order of shade-and-redirection operations
prevents the much finer interleaving of the final solution from recreating it.

## Complete cycle

```mermaid
flowchart TD
    Start["Start: no black nodes"] --> Roots["Shade every root"]
    Roots --> Gray["Find gray node i"]
    Gray --> Left["Read and shade left successor"]
    Left --> Right["Read and shade right successor"]
    Right --> Black["Make i black"]
    Black --> More{"Any gray nodes remain?"}
    More -->|"yes"| Gray
    More -->|"no"| Append["Append all remaining white nodes"]
    Append --> Reset["Reset black nodes to white"]

    Mut["Mutator runs concurrently"] --> M21["Shade new/previous target"]
    M21 --> M22["Redirect edge"]
    M22 --> Mut
```

## Two correctness guarantees

The paper defines:

- **CC1: garbage is eventually appended.** A garbage node present at the start
  of an appending phase is appended by the end of the next appending phase.
- **CC2: appending garbage is the collector's only graph-shape modification.**
  The collector alone removes garbage nodes and changes their shape; the
  mutator modifies reachability by ordinary edge redirection.

CC1 and CC2 appear in the glossary and are proven in Sections 4–6, pages
970–973.

## Why the two appending phases matter

Garbage is not necessarily collected in the cycle immediately following the
mutation that made it unreachable. A conservative delay is allowed.

```mermaid
flowchart TD
    N["Cycle N marking"] --> Miss["Node becomes garbage"]
    Miss --> NA["Cycle N appending"]
    NA -->|"may miss it"| Next["Cycle N+1 marking"]
    Next --> NNext["Cycle N+1 appending"]
    NNext --> Free["Node is guaranteed to enter the free list"]
```

The paper intentionally rejects solutions that guarantee immediate
collection of garbage created during marking. It also requires the collector
not to append reachable nodes: the write barrier and color invariants are what
prevent that.

## Open questions

- [ ] Which atomic operations in the fine-grained algorithm correspond to
      separate machine instructions in modern implementations?
- [ ] How does the special free-list/NIL root simplify reachability and why does
      it not obscure the actual mutator/collector synchronization?
- [ ] Modern GCs combine this tri-color scheme with forwarding pointers,
      card tables, remembered sets, or read barriers. Which assumptions does
      this paper leave outside its scope?
- [ ] The paper explicitly declines practical significance. Which of its
      synchronization constraints transfer to modern stop-the-world hybrids,
      and which do not?
