# Load-aware switch (estimated)

Trace: [1, 8, 1] users, 180 s per phase. Switch rule: draft model at or below 4 users, plain decoding above.
Measured server start-up time (lost per switch): draft 42.3 s, ngram 35.4 s, ngram4 36.5 s, none 35.4 s.

## chat

| Policy | Tokens | vs always none | Restarts |
|---|---|---|---|
| always none | 19,621 | 1.00x | 0 |
| always draft | 18,831 | 0.96x | 0 |
| switch (restart) | 17,679 | 0.90x | 2 |
| switch (instant, upper bound) | 21,197 | 1.08x | 0 |
- 60 s phases: switch 0.54x of best fixed mode
- 180 s phases: switch 0.90x of best fixed mode
- 600 s phases: switch 1.03x of best fixed mode
- 1800 s phases: switch 1.06x of best fixed mode

## summarize

| Policy | Tokens | vs always none | Restarts |
|---|---|---|---|
| always none | 16,644 | 1.00x | 0 |
| always draft | 13,752 | 0.83x | 0 |
| switch (restart) | 14,479 | 0.87x | 2 |
| switch (instant, upper bound) | 17,363 | 1.04x | 0 |
- 60 s phases: switch 0.52x of best fixed mode
- 180 s phases: switch 0.87x of best fixed mode
- 600 s phases: switch 0.99x of best fixed mode
- 1800 s phases: switch 1.03x of best fixed mode
