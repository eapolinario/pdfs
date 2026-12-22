# 6. Design an immutable shipment system

Covers §§9–10 (p. 6).

## Read pass

Read the conclusion and §9 before designing. The goal is to balance immutability
with the actual cost of storage, copying, and reading.

> “We need immutability to coordinate at ever increasing distances. We can afford
> immutability given room to store data for a long time.”
>
> — §10, p. 6

> “Denormalization consumes storage as a data item is copied multiple times in a
> DataSet.”
>
> — §9.1, p. 6

> “The amount of write amplification and the difficulty involved in reading the
> data” are related: aggressive merging can reduce read work at the expense of
> additional writing.
>
> — §9.2, p. 6

## Scenario

A retailer wants a shipment-tracking system with these properties:

- several warehouses emit shipment observations;
- a courier can add a status event after a shipment leaves the warehouse;
- users need the current status;
- analysts need to replay all events;
- an offline job may join shipment history with a customer snapshot;
- replicas and cache nodes may fail or return after an outage;
- no event or status may be silently overwritten.

Design the system at the level of an architecture document. There is no single
correct implementation.

## Exercise — Produce one page

### 1. Facts and views

Separate:

- observed facts;
- derived facts;
- mutable caches; and
- presentation-only fields.

Give three examples of each.

### 2. Append-only event model

Design at least five event types. Include:

- shipment identity;
- event time and observation time;
- source;
- immutable payload ID or content ID; and
- a correction or supersession mechanism.

Explain whether an event is corrected by a new event or by replacement.

### 3. Inside/outside boundary

Name the inside transactional store and the outside immutable artifacts.
Choose an ID scheme for at least one exported DataSet.

### 4. Current view

Explain how the current status is derived. Is the state a snapshot, a LSM, a
materialized cache, or a combination?

### 5. Historical and offline views

Define:

- a stable snapshot for one timestamp;
- an immutable DataSet for an analyst;
- a join with a customer snapshot; and
- a replay query.

### 6. Replication

Choose a block or object granularity and a replica policy. Explain:

- how replicas can differ in location;
- what object ID prevents stale-content confusion;
- how a namespace or catalog can change to point at a new DataSet; and
- how a failed replica is repaired.

### 7. Read optimization

Choose at least two representations:

- an index;
- a denormalized table;
- a partitioned DataSet;
- a column-oriented copy; or
- a cached current-status view.

Explain which invariant remains true for every representation.

### 8. Trade-off statement

Write the cost of each choice:

- extra storage;
- write amplification;
- replication traffic;
- read latency;
- schema or interpretation complexity.

End with:

> We chose **X** because **Y**, while accepting **Z**.

## Suggested structure

```text
1. Invariants
2. Event and ID model
3. Current-state view
4. DataSet snapshots
5. Replication and recovery
6. Read optimizations
7. Trade-offs
8. Failure cases
```

## Worked check — What makes the design coherent?

A coherent design should make these statements true:

- New shipment observations do not rewrite old events.
- The current status is derived and can be rebuilt.
- A DataSet has a stable ID, fixed schema, fixed contents, and explicit source
  snapshot.
- The relational and DataSet sides are joined at comparable time boundaries.
- A replica copies a named immutable object or block, not an in-place mutable
  row.
- A cache miss or cache loss does not change the underlying source facts.
- Physical optimization has an explicit semantic invariant.

Your design should include at least one **dark side**: storage cost, write
amplification, stale namespace data, schema interpretation, privacy/deletion,
operational complexity, or eventual consistency in replicas.

## Self-check

Close the paper and answer aloud:

1. What stays immutable in your design?
2. What facade of change does the API present?
3. What has to be versioned or named so that a reader can understand it?
4. At what point do copies stop being a representation of the same semantics?
5. Why is your design safer, slower, or more expensive than the simpler mutable
   alternative?

**Strong answer:** it should be possible to delete or fail a cache or replica
without changing the logical history. The remaining event log or immutable
DataSets must still be sufficient to derive the views the system promises.
