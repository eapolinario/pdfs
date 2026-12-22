# 3. Semantic versus physical immutability

Covers §§5.1–5.6 (p. 3).

## Read pass

Read §5 from beginning to end. The key distinction is that **immutable meaning**
does not require immutable implementation. A copy may gain an index, a skinny
projection, a new encoding, or a new physical partition while remaining the
same DataSet to a reader.

> “What's important about a DataSet is that it appears to be unchanging from the
> standpoint of the reader.”
>
> — §5.1, p. 3

> “You need to know what the Immutable Bits Actually Mean!”
>
> — §5.4, p. 3

> “You can create new DataSets that refer to one or many other pre-existing
> DataSets to create a new representation of their data.”
>
> — §5.5, p. 3

## Exercise A — Separate identity, meaning, and bits

For each proposed transformation, decide whether it is a lossless
**representation change**, a **semantic change**, or ambiguous without more
metadata:

1. add a secondary index to a DataSet;
2. store an identical table in column-oriented format;
3. change millimetres to centimetres without changing metadata;
4. renumber enum values but retain the enum-to-label mapping;
5. renumber enum values and discard the mapping;
6. reimplement a `region` field as a 2-character code;
7. partition the DataSet by region;
8. create a new DataSet containing only the two columns needed by a dashboard;
9. replace `President Bush` with a generic `President` label;
10. copy the same bytes to another host.

For every **ambiguous** or **semantic** case, write the metadata required to make
it unambiguous.

## Exercise B — Use a projection as an exercise

Given a DataSet with:

```text
Customer(ID, name, region, manager, manager_phone, lifetime_value)
```

1. Define a derived skinny table containing only `ID, region, lifetime_value`.
2. Explain why that table can be a new representation but not a replacement for
   the full DataSet.
3. List two read patterns that benefit from the slim copy.
4. Name two invariants that must remain true if the projection is considered
   equivalent for a dashboard.

## Exercise C — Normalize or denormalize?

A current-state database has duplicated `manager_phone` values across employee
rows. Explain the paper's update anomaly. Then make the trade-off table:

| Representation | Update cost | Read cost | Storage cost | Suitable when | |
| --- | --- | --- | --- | --- | --- |
| normalized | | | | | |
| denormalized | | | | | |

A denormalized immutable DataSet may contain the manager phone in many rows.
Why is updating it less dangerous if the rows belong to a fixed DataSet? What
new risk remains?

## Worked example

Suppose one DataSet stores employee IDs and salary values. A second DataSet
stores the same rows in a column-oriented representation. The second DataSet
has a new ID and schema but claims the same meaning.

```text
Projection / transformation invariant:
  for every employee ID, salary(new representation)
  == salary(original representation)
```

It is reasonable to describe the new DataSet as a semantically unchanged
representation, so long as the units, types, and encoding are declared. The
physical representation has changed; the reader's view has not.

This differs from renaming a field or changing an enum with no mapping. Those
operations can change meaning even if the number of bytes stays constant.

## Self-check

Close the paper and answer aloud:

1. What is the difference between physical and semantic immutability?
2. Why can an index or copy be allowed inside an immutable DataSet?
3. What makes descriptive metadata different from prescriptive database DDL?
4. Why might normalization be unnecessary for immutable data?
5. What can be optimized without changing the DataSet's identity or meaning?

**Strong answer:** immutable meaning, rather than immutable bytes, is the
contract between the producer and reader. Adding a valid representation can
optimize reads; changing units or interpretation requires a new semantic
definition and usually a new DataSet identity.
