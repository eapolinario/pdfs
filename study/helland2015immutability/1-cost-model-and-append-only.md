# 1. From cost model to append-only

Covers the abstract and §§1–2.2 (p. 1).

## Read pass

Read the abstract and §§1.1–2.2. While reading, mark each claim in one of three
categories:

- technology has changed;
- coordination has become more difficult;
- an immutable representation now makes sense.

The central shift is not “storage became infinite.” It is that storage became
cheap enough to keep multiple representations and histories without asking every
writer to coordinate with every reader.

> **The changed trade-off.** “Now, all these have changed using cheap computation
> (with many-core), cheap commodity disks, and cheap DRAM and SSD, while
> coordination with latches gets harder because latch latency loses lots of
> instruction opportunities.”
>
> — §1, p. 1

> **The source-of-truth model.** “The truth is the log. The database is a cache of
> a subset of the log.”
>
> — §2.1, p. 1

## Exercise A — Complete the cost model

Draw a two-row table with the old and current conditions. Add one sentence of
consequence for each of these columns:

| Column | Computation | Storage | Coordination | Distribution |
| --- | --- | --- | --- | --- |
| Historically expensive? | | | | |
| Current consequence? | | | | |

Do not use “distributed systems are easy” as an answer. Use the paper's idea of
**ambiguity**: when systems are distant, some information that may already exist
has not reached you.

## Exercise B — Label observations and derivations

Suppose a checking application receives these events:

1. the bank received a transfer of $40;
2. an existing account paid a debit of $12;
3. the account balance is $328;
4. a customer view says “account is healthy”; and
5. the 2025 amortized expense for a server is $50.

For each item, classify it as:

- **observed fact**;
- **derived fact**; or
- **presentation/cache**, if it is neither a fact nor a calculation.

Then identify what must be retained so a later reader can recompute items 3–5.

## Exercise C — Reconcile ledger and database

You have:

- an append-only event log;
- a relational table that holds the latest account balance; and
- an index that accelerates queries by account owner.

Sketch arrows for write, derive, read, and rebuild. Add a failure scenario:

> The relational table is missing, but the event log and a copy of the schema are
> intact.

What can be rebuilt, and what may be lost? What is the source of truth in this
model?

## Worked example

For a tiny inventory service:

```text
Observed facts:
  10:00  purchase  sku=A qty=3
  10:04  sale      sku=A qty=1

Derived fact:
  stock(A, 10:04) = 2

Cached presentation:
  Dashboard: “A — 2 in stock — last updated 10:04”
```

The purchase and sale are append-only observations. The stock count is derived
from them. The dashboard is a cache of that derivation and may be stale. If the
dashboard is wrong, the fix is to rebuild or supersede the cache—not erase the
observed facts.

This is the bookkeeping pattern in §2.2: corrections are represented by new
entries, not by changing the original entry. It does not make every system a
ledger, but it is a useful invariant: the log, or some complete set of facts,
remains capable of reconstructing the derived state.

## Self-check

Close the paper and answer aloud:

1. What changed in the cost model, and what remained costly?
2. Why can an append-only log reduce coordination between writers and readers?
3. What is the difference between an observed fact, a derived fact, and a cache?
4. What does “the truth is the log” mean for a database with mutable rows?

**Strong answer:** it means that latest-state tables and indexes are valid derived
views, not necessarily the authoritative history. A different view can be rebuilt
from the facts, while the original facts remain intact.
