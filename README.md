# job-critical-path-analyzer

Created and owned by Shoukhin.

Compute earliest/latest job times, critical paths and scheduling slack for a dependency DAG.

Python 3.10+. Standard library only. Save the example as input.json and run `python tool.py input.json`.

```json
{
  "jobs": [
    {
      "id": "prepare",
      "duration": 3,
      "depends": []
    },
    {
      "id": "test",
      "duration": 5,
      "depends": [
        "prepare"
      ]
    },
    {
      "id": "docs",
      "duration": 2,
      "depends": [
        "prepare"
      ]
    },
    {
      "id": "release",
      "duration": 1,
      "depends": [
        "test",
        "docs"
      ]
    }
  ]
}
```

Durations are nonnegative integer time units. Unlimited parallel execution and finish-to-start dependencies without lag are assumed. A deterministic topological traversal rejects cycles and unknown dependencies. The backward pass computes latest times against the earliest possible overall finish; slack is latest minus earliest start. Zero-slack tasks are critical, and one reproducible longest path is returned (ties by task ID). This is a mathematical model, not a resource-constrained scheduler or job executor.

Tests: `python -m unittest -v`.

MIT License. See LICENSE.
