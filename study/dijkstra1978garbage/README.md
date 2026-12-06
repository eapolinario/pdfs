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

```text
                 roots
                  |
                  v
    +-------+    +-------+    +-------+
    |  Root | -> |   A   | -> |   C   |
    +-------+    +-------+    +-------+
                  |
                  v
                +-------+
                |   B   |
                +-------+

    C is reachable through A and, in this example, must not be recycled.

    +-------+
    |   X   |    X has no path from any root: X is garbage.
    +-------+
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

```text
       +----------+  shade a successor   +----------+
       |  White   | --------------------> |   Gray   |
       +----------+                       +----------+
            ^                                  |
            |                                  | scan node
            | append phase resets             v
       +----------+  shade its successors +----------+
       |  White   | <-------------------  |  Black   |
       +----------+                       +----------+
             reset after appending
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

```text
if root is white:
    root = gray
```

Roots are reachable by definition, so a white root is not a valid part of the
final state. Gray means "reachable, but not finished".

### 2. Select a gray node

The collector repeatedly scans nodes. For a selected gray node `i`, it performs
the fine-grained operations:

```text
C1.1: ml = i.left_successor
C1.2: shade the node named ml
C1.3: m2 = i.right_successor
C1.4: shade the node named m2
C1.5: i = black
```

These operations are drawn separately because, in the paper, the collector and
mutator may interleave between each one. Section 6 describes these as atomic
operations on page 973.

The sequence can be drawn as:

```text
gray i
  |
  +-- C1.1 read left successor --> C1.2 shade left target
  |
  +-- C1.3 read right successor -> C1.4 shade right target
  |
  +-- C1.5 make i black
```

After `C1.5`, node `i` is finished. Its known successors are gray or black.

### 3. Repeat until no gray node remains

The collector scans repeatedly until a complete pass finds no gray node.

```text
while any gray node exists:
    i = a gray node
    read left successor
    shade left successor
    read right successor
    shade right successor
    make i black
```

A gray node is only gray for the time needed to reach its successors. Once it
becomes black, the collector does not revisit it merely because an edge is
added from that node later; the mutator write barrier handles that case.

At successful marking completion:

```text
+----------------------+--------------------------------+
| reachable node       | black or gray?                 |
+----------------------+--------------------------------+
| gray node remaining  | none                           |
| reachable node       | every one was reached: black   |
| unreachable node     | no path reached it: white      |
+----------------------+--------------------------------+
```

### 4. Inspect every node for appending

The appending phase is a linear pass. It reads every node in fixed order:

```text
for i = 0 through M - 1:
    if i is white:
        append i to the free list
        remove i's outgoing edges
    else if i is black:
        reset i to white
```

The paper presents this as the collector's only modification of graph shape:
appending a garbage node. Resetting black nodes to white changes node
attributes, not graph structure. Section 4 gives this coarse-grained form on
page 970, and the fine-grained result retains the two-phase structure.

## Exact mutator write-barrier steps

The mutator is the application. It does not need a stop-the-world mark phase,
but it cannot silently introduce an edge to an unknown-white node.

The fine-grained mutator operations are:

```text
M2.1: shade the target of the previously redirected edge
M2.2: redirect an outgoing edge to a reachable node
```

The interleaving for one edge change is:

```text
Mutator                         Graph
---------                       -----
M2.1 shade old/new target       target: white -> gray
M2.2 redirect source's edge     source -> target
```

The shade operation is intentionally independent of the edge source:

```text
if target is white:
    target = gray
else if target is gray:
    leave gray
else if target is black:
    leave black
```

Shading is enough to make the target reachable for marking purposes, but it
does not prove anything about its outgoing successors. It stays gray until the
collector scans it.

## Why the write barrier is necessary

The A/B/C counterexample explains it. `A` and `B` are permanently reachable;
`C` is reachable through a changing edge.

```text
Initial state:

    A --> C
    B ---- no edge to C

Mutator repeatedly alternates:

    1. B --> C
       A --> C

    2. remove A --> C
       C is reachable only through B

    3. A --> C
       remove B --> C

    4. C is reachable only through A
```

A collector that reads `A` and `B` at separate moments can miss `C`:

```text
Collector examines A
        |
        v
    C appears reachable only through B

Collector examines B
        |
        v
    C appears reachable only through A
```

The reverse-A/B alternation can therefore keep `C` reachable while neither
edge is seen in a position the collector considers inspectable. Shading each
new edge target makes `C` gray, preserving it for collection scanning.

The paper makes this counterexample explicit on pages 969–970. Section 6 and
its P2/P3 invariants show how the order of shade-and-redirection operations
prevents the much finer interleaving of the final solution from recreating it.

## Complete cycle

```text
                         MAJOR COLLECTION CYCLE
  +----------------------------------------------------------------+
  |                                                                |
  |  MARKING PHASE                                                 |
  |                                                                |
  |  Start: no black nodes                                         |
  |      |                                                         |
  |      v                                                         |
  |  Shade all roots: white -> gray                                |
  |      |                                                         |
  |      v                                                         |
  |  Find gray node i                                              |
  |      |                                                         |
  |      +-> read left successor                                   |
  |      +-> shade left successor                                  |
  |      +-> read right successor                                  |
  |      +-> shade right successor                                 |
  |      +-> make i black                                          |
  |      |                                                         |
  |      v                                                         |
  |  Any gray nodes remain? -- yes --> repeat                      |
  |      |                                                         |
  |      no                                                       |
  |      v                                                         |
  |  Marking complete: nonwhite reachable nodes are black         |
  |                                                                |
  |  APPENDING PHASE                                               |
  |                                                                |
  |  For each node i:                                              |
  |      if white -> append i to free list                         |
  |      if black -> reset i to white                              |
  |                                                                |
  +----------------------------------------------------------------+

  Mutator runs concurrently:
      shade previous target
      redirect edge to reachable node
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

```text
Cycle N marking
    |
    v
Node becomes garbage while marking/appending
    |
    v
Cycle N appending
    |
    +-> may miss it
    |
    v
Cycle N+1 marking
    |
    v
Cycle N+1 appending
    |
    v
Node is guaranteed to enter the free list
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
