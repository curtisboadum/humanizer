# Why we rebuilt the ingest pipeline

Here is an overview of the changes we shipped this quarter.

The old pipeline was slow and half-finished. It mattered to the team, and it changed how we work.

We processed four million events a day, and the queue fell behind every Friday.

The batching layer coalesces writes. The windowing pass reduced wait times.

Each flush waits three seconds for writes to coalesce.

```python
# The queue drains in two seconds.
def flush(batch: list[Event]) -> None:
    writer.write_all(batch)
```
