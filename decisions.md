# Design Decisions

1. Database Structure
PostgreSQL provides strong ACID guarantees. Row-level locking ensures safe ticket decrement.

2. Race Condition Handling
Used SELECT FOR UPDATE inside transactions.
Rejected in-memory locks and optimistic-only locking.

3. Scaling Bottlenecks
Database contention on hot events.
Future: sharding, Redis counters, async confirmation.
