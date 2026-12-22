# Immutability Changes Everything

Pat Helland, CIDR 2015 · 6 pp.

- PDF: [`files/helland2015immutability.pdf`](../../files/helland2015immutability.pdf)
- Source: <https://www.cidrdb.org/cidr2015/Papers/CIDR15_Paper16.pdf>

This series turns the paper's six-page survey into a stack of small, practical
reading exercises. The aim is not to memorise terms such as LSM or copy-on-write.
It is to be able to explain why a system changes, which parts of it never change,
and which representation is only a façade of change.

## How to use the series

For each exercise:

1. Read only the cited pages first.
2. Answer the prompt on paper or in a text file before reading the hints or
   worked example.
3. Finish with a spoken 60-second explanation. If it takes more than that to
   distinguish **identity**, **content**, **meaning**, and **physical storage**,
   return to the exercise.

A first pass takes about 75–90 minutes. A second pass is mainly the capstone
and may take another 45 minutes.

## Exercise index

| Exercise | Paper | Focus | Time |
| --- | --- | --- | --- |
| [1. From cost model to append-only](1-cost-model-and-append-only.md) | Abstract, §§1–2.2, p. 1 | Why storage, distribution, and ambiguity change the design | 15 min |
| [2. Inside, outside, and DataSets](2-inside-outside-and-datasets.md) | §§2.3–4.3, pp. 2–3 | State, exports, snapshots, identities, and relational joins | 20 min |
| [3. Semantic versus physical immutability](3-semantic-immutability.md) | §§5.1–5.6, p. 3 | Preserving meaning while changing representation | 15 min |
| [4. Versions, MVCC, LSM, and COW](4-versions-lsm-cow.md) | §§6.1–6.4, p. 4 | Making a mutable facade over immutable versions | 20 min |
| [5. Replication and the physical stack](5-replication-and-hardware.md) | §§7.1–8.2, pp. 4–5 | Blocks, names, consistent hashing, SSDs, and shingled disks | 20 min |
| [6. Design an immutable shipment system](6-capstone.md) | §§9–10, p. 6 | Reconcile the whole stack and its trade-offs | 45 min |

## The shape of the argument

Hold this progression while reading:

1. **Cheap storage + long distance + incomplete knowledge** make coordination
   harder and make retained immutable facts useful (§§1.1–1.2, p. 1).
2. **Append-only facts and derived results** can separate a source of truth from
   the mutable cache that presents it (§2, p. 1).
3. **Inside transactional state** and **outside immutable state** behave
   differently: inside data is changed by update, outside data is superseded by
   a new identity or version (§3, pp. 2–3).
4. **DataSets** let computations work over fixed tables and schemas while joining
   with frozen database data (§4, pp. 2–3).
5. **Semantic immutability** allows physical copies, indices, partitions, and
   representations to vary as long as the reader sees the same meaning (§5,
   p. 3).
6. **Versions, LSMs, and COW** present change while writing immutable objects
   (§6, p. 4).
7. **Names, blocks, replicas, and hardware** show the pattern repeating below
   applications (§§7–8, pp. 4–5).
8. **The price** is storage, write amplification, denormalization, and possible
   complexity when interpretation matters (§§9–10, pp. 6).

## Open questions

- [ ] What is the precise boundary between an immutable fact and a mutable
      interpretation of that fact?
- [ ] When an immutable event log contains a bad event, is correction a new
      fact, a tombstone, a replacement DataSet, or a change to the original?
- [ ] How should a DataSet's descriptive metadata handle meaning-changing
      migrations: a new enum value, changed units, or changed identity rules?
- [ ] Does location independence require the same implementation for read and
      write, or can an immutable store cooperate with a strongly consistent
      catalog as §7.5 suggests?
- [ ] A name can be rebound to new contents. If identity includes the name, is
      the name a version identifier or merely a pointer? What invariant does a
      system need to make the answer clear?
- [ ] Where are modern object or lakehouse stores the pattern's strongest
      example, and where do access-control, deletion, and privacy requirements
      invalidate the paper's assumptions?
