# Cost Tracking Reference

> Load this on-demand when the user asks about costs or before batch operations.

## Pricing Table

| Model | Resolution | Cost/Image | Notes |
|-------|-----------|-----------|-------|
| 3.1 Flash | 512 | $0.045 | Quick drafts |
| 3.1 Flash | 1K | $0.067 | Standard |
| 3.1 Flash | 2K | $0.101 | Default |
| 3.1 Flash | 4K | $0.151 | Print/hero images |
| 2.5 Flash | 1K | $0.039 | Shuts down March 15, 2027 |
| Batch API | Any | ~50% of above | Asynchronous, higher latency |

From https://ai.google.dev/gemini-api/docs/pricing. There is no free tier for these models.

## Cost Tracker Commands

```bash
# Log a generation
cost_tracker.py log --model gemini-3.1-flash-image --resolution 1K --prompt "coffee shop hero"

# View summary (total + last 7 days)
cost_tracker.py summary

# Today's usage
cost_tracker.py today

# Estimate before batch
cost_tracker.py estimate --model gemini-3.1-flash-image --resolution 1K --count 10

# Reset ledger
cost_tracker.py reset --confirm
```

## Storage

Ledger stored at `~/.banana/costs.json`. Created automatically on first use.
