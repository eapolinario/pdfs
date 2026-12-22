# 4. Versions, MVCC, LSM, and COW

Covers §§6.1–6.4 (p. 4).

## Read pass

Read §6 as a description of **how a changeable system is built out of immutable
versions**. Distinguish:

- the immutable value in each version;
- the relationship among versions;
- the mutable façade that reads and resolves those versions; and
- the storage mechanism that makes a new version possible.

> “Everything changeable can be understood as a bunch of versions.”
>
> — §6.2, p. 4

> “A linear version history is sometimes referred to as being strongly consistent.
> One version replaces another.”
>
> — §6.1, p. 4

> “LSM presents a facade of change atop immutable files.”
>
> — §6.3, p. 4

## Exercise A — Record a version history

Start from this key/value state:

```text
T1:  account=A balance=100 region=EU
T2:  account=A balance=125 region=EU
T3:  account=A balance=125 region=deleted
```

Represent T1–T3 as immutable version records. Do not overwrite T1 or T2.
Include a tombstone for the deleted region and a timestamp or snapshot number.

Then answer:

1. How can a reader see T1, T2, or T3 as a stable snapshot?
2. What extra entry is needed to represent T3 if T3 uses an update delta rather
   than a full copy?
3. What has to be retained if a reader may need to reconstruct T2 from T1 and
   the later changes?

## Exercise B — Linear history or DAG?

Draw both options for a value that has two conflicting candidates:

```text
Linear:
  base -> version-10 -> version-11

DAG:
  base -> candidates V11-A and V11-B
```

For each shape, explain:

- which operation sees a single current version;
- how many parents a version may have;
- whether this is replacement or merge;
- where a conflict resolution policy lives.

The paper says a DAG is sometimes called eventual consistency (§6.1). Do not
simply equate the graph shape with a consistency guarantee; explain what metadata
and a read or merge policy add.

## Exercise C — Replay an LSM

Imagine this sequence:

```text
Memtable:      set(A, 12), set(B, 20)
Level-0 file:  set(A, 15)
Level-1 file:  set(B, 20), set(A, 10)
```

1. Search newest to oldest and state the result for A and B.
2. Explain why one file per level is a useful read rule.
3. Merge the two records for A. Which record wins, and what may remain after the
   compaction?
4. Describe why the merge creates new immutable files and may not delete the old
   files immediately.

## Exercise D — Copy-on-write

A log file records `{key=A, value=15}`. A copy-on-write store first writes the
change to immutable log storage and later produces a new LSM level.

Sketch the steps for:

1. receiving the write;
2. putting it in memory;
3. logging it for recovery;
4. creating a new immutable file;
5. merging it into the current view.

Then identify one benefit and one cost:

- Benefit: old and new versions can coexist without an in-place overwrite.
- Cost: the same logical change may be copied several times.

## Worked example — MVCC

A database can assign immutable snapshot `S1` to reader R1 and `S2` to reader R2.
The update log can hold:

```text
S1: row=old
S2: row=new
```

R1 and R2 are not reading mutable row cells in a race. They are reading
immutable versions as of different times. The database presents a different
snapshot but keeps a version history or enough delta metadata to reproduce it.

In a real implementation, garbage collection decides when old versions are no
longer needed. Immutability does not require keeping versions forever; it
requires a clear rule for identity and retention.

## Self-check

Close the paper and answer aloud:

1. What is the relationship between an immutable version and a mutable database
   facade?
2. How does MVCC turn transactions into snapshot reads?
3. Why can an LSM search multiple immutable files and still present one key/value
   store?
4. Why does COW write a new object rather than change an old object in place?
5. What metadata is required to reconstruct or merge versions safely?

**Strong answer:** current-state APIs are projections over immutable versions.
MVCC supplies snapshot identity, LSM supplies staged immutable files, and COW
supplies the write mechanism that makes the façade appear to change.
