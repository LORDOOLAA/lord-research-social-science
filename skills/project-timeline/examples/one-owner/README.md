# One owner, two independent tasks

```bash
python3 scripts/timeline.py --dir examples/one-owner
```

The dependency graph has two independent tasks, so it starts them both on
2027-01-04 and finishes on 2027-01-19. One student cannot do both, so the real
schedule runs them one after the other and finishes on 2027-01-29.

The output says both dates, marks the literature sweep as waiting 10 days for its
owner, and puts the link between the baseline and the sweep in the critical
sequence, marked as one person's time rather than a dependency. Against the
2027-01-20 deadline it reports a 9-day overrun, where the graph alone reported
that the plan fit.

Cut value: 5 days for the draft, which is the only task that ends the plan.
