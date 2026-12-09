# Why we rebuilt the ingest pipeline

Great question! Here is a quick overview of the changes we shipped this quarter.

The old pipeline was not just slow, it was a testament to the vibrant landscape of half-finished ideas. It was a pivotal moment for the team, and it underscored something crucial about how we work.

At its core, the problem was simple: we processed four million events a day, and the queue fell behind every Friday. Let's dive into what changed.

- **Throughput:** The batching layer coalesces writes.
- **Latency:** The windowing pass reduced wait times.

The new batching layer coalesces writes for two seconds before flushing. That is the real win. Read that again.

```python
# The queue drains in two seconds.
def flush(batch: list[Event]) -> None:
    writer.write_all(batch)
```

Overall, it was a step in the right direction, and the future looks bright.
