# 2. Inside, outside, and DataSets

Covers §§2.3–4.3 (pp. 2–3).

## Read pass

Read §2.3 on ordered change, §3 on data on the outside, and §4 on DataSets.
Pay attention to three separate dimensions that the paper combines:

- whether data is mutable;
- whether data is physically local or unlocked; and
- whether its identity is a stable row value or a named immutable object.

> **Inside data.** “Data on the inside lives in a transactional world with
> changes applied in a serializable fashion (or something close to that).”
>
> — §3.1, p. 2

> **Outside data.** It “is Immutable,” “is Unlocked,” “Has Identity,” and
> “Maybe [is] versioned.”
>
> — §3.2, p. 2

> **DataSet.** “a fixed and immutable set of tables” whose schema and contents
> are captured when it is created.
>
> — §4.1, p. 2

## Exercise A — Classify the data boundary

For each object, decide whether it belongs most naturally on the **inside**, on
**the outside**, or in a **both**/bridge position:

| Object | Inside / outside / both | What may change? | What identity should it have? |
| --- | --- | --- | --- |
| active shopping-cart row | | | |
| invoice PDF sent to a customer | | | |
| order-created event | | | |
| frozen database snapshot | | | |
| daily inventory DataSet | | | |
| customer-facing API response | | | |

Rules of thumb:

- An object on the inside is usually changed through a transaction.
- An object on the outside can be copied, unlocked, and read without database
  locking.
- A versioned outside object should be replaced by a new object, not updated.

## Exercise B — Give a DataSet a contract

Design `Shipments-2025-Winter`, an immutable DataSet for delivery analysis.
Choose a schema with at least four fields and write a small contract:

```text
DataSet ID:
Creator:
Creation time:
Input snapshot or source IDs:
Schema:
Rows:
Read API:
Deletion policy:
How is meaning preserved if the schema is later reimplemented?
```

Now write a query that could join this DataSet with a relational table. Use a
snapshot or frozen timestamp on the transactional side. Explain why the join is
safe.

## Exercise C — Trace a stale reader

An order system exports a new immutable DataSet every hour. A current customer
balance table updates continuously.

1. Reader A joins at 10:00 using the 10:00 snapshot.
2. Reader B joins at 10:30 using the 10:00 DataSet but latest database values.
3. Reader C joins at 11:00 using the 11:00 DataSet and latest database values.

Which reader has the clearest semantics? Which reader may combine coherent local
representations with an unrelated time boundary? What data or metadata would
reduce that ambiguity?

## Worked example

Suppose `orders_today` contains 1,000 order rows in a database and
`Dataset-D42` contains an exported copy of that exact selection.

```text
Inside:
  orders_today (row updates permitted)

Outside:
  Dataset-D42
  ID = D42
  contents = rows as of snapshot S
  schema = Order ID, SKU, quantity, region
```

A reader can join the DataSet with another snapshot of `orders_today` because the
outside copy does not change during the calculation. There is no need to hold row
locks on D42, although the database snapshot may still need a stable version.

> “Locking (or snapshot isolation) provides a version of the relational database,
> which may be joined.”
>
> — §4.3, p. 3

## Self-check

Close the paper and answer aloud:

1. Is inside-versus-outside mainly a storage decision or a coordination decision?
2. What makes a DataSet fixed and immutable?
3. When can a relational snapshot safely join an outside DataSet?
4. What is the advantage of giving outside objects stable identity?
5. How can an outside object move or be copied without becoming more mutable?

**Strong answer:** stable identity separates the object's identity and contents
from the name or location used to find it. Readers can copy the same bytes and
still reason about the same DataSet.
