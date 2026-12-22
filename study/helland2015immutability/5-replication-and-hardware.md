# 5. Replication and the physical stack

Covers §§7.1–8.2 (pp. 4–5).

## Read pass

Read §7 and §8. The paper is repeating the same pattern at lower layers:

- immutable content;
- stable identity;
- a mutable or external mapping;
- copy-on-write; and
- recovery through references rather than in-place updates.

> “Neither the identity nor the content [of an immutable file] can change!”
>
> — §7.3, p. 5

> “GFS and HDFS also provide a namespace that can be changed! The logical name
> of an immutable file may be changed to something else.”
>
> — §7.4, p. 5

> “When storing immutable data within a consistent hash ring, you cannot get stale
> versions of the data. Each block stored has the only version it will ever have!”
>
> — §7.5, p. 5

## Exercise A — Separate namespace and content

Use this table:

| Name | GUID / identity | Contents |
| --- | --- | --- |
| `/reports/2025-current.pdf` | | |
| `/reports/2025-current.pdf` after a rebind | | |
| `block-7f3a` | | |

Assume the first name initially points to GUID `A`, whose bytes are immutable.
Then the name is rebound to GUID `B`, whose bytes are different.

Answer:

1. Did GUID `A` change?
2. Did GUID `B` change?
3. Did the logical name change?
4. If `/reports/2025-current.pdf` is used as an identity, what invariant has been
   violated?
5. How can a system provide `current` while preserving old content and old IDs?

## Exercise B — Replicate immutable blocks

Suppose a file has two blocks:

```text
file F
  block 1 = GUID B1
  block 2 = GUID B2
```

Each block is placed on three replicas in three fault zones.

Draw a simple layout:

```text
F -> B1 -> [zone A, zone B, zone C]
  -> B2 -> [zone A, zone B, zone C]
```

Now add two failure scenarios:

1. replica B1 in zone B becomes unavailable;
2. a new copy of B1 is requested while B1's replicas are being rebuilt.

Explain why copying B1 may be simpler than replicating a mutable file. What
metadata and reference counts are still required?

## Exercise C — Consistent hashing and names

Take a small consistent-hash ring with nodes `A`, `B`, `C`, and `D`. Place the
immutable block IDs `B1`, `B2`, and `B3` onto successor nodes. Add a new node
`C2` between `C` and `D`.

Answer:

1. Which blocks may move after `C2` joins?
2. Why cannot a read of an immutable block return an older logical version of
   that block's content?
3. What can still go stale in this system: the block, the namespace mapping, or
   both?
4. How does the system avoid the namespace carrying each Data Node's failure
   state?

## Exercise D — Trace COW through hardware

Match each layer to the operation it makes invisible:

| Layer | Immutable unit | Facade of change | Operation hidden |
| --- | --- | --- | --- |
| SSD | physical block / block version | logical block address map | |
| shingled HDD | write band or log segment | disk-controller position | |
| LSM store | immutable SST/log file | key/value store | |
| file system | immutable file/block | namespace / path | |

For each row, write one sentence explaining how the façade differs from the
underlying immutable unit.

## Worked example

GFS/HDFS-style storage separates:

```text
namespace:  /dataset/current -> GUID F
content:    F -> [B1, B2, B3]
blocks:     B1, B2, B3 are immutable and replicated
```

A file name can be rebound, but none of the blocks or the file's immutable GUID
mapping is rewritten. Recovery can copy blocks based on their GUIDs. If the
name is mutable, it is the name that changes, not the immutable content behind
it.

## Self-check

Close the paper and answer aloud:

1. What is the advantage of immutable blocks for replication?
2. What is the difference between a file name and a file identity?
3. How can immutable data make a consistent-hash store easier to operate?
4. How do SSD wear leveling and shingled disks use COW?
5. Which layer still contains mutable state even when the data is immutable?

**Strong answer:** names and catalogs may change while GUIDs and block contents
remain fixed. Replication becomes copying known bytes, and hardware or metadata
maintains the façade that presents mutable storage.
