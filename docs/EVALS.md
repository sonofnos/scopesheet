# Evals

Each sentence is labelled with the catalogue items it asks for. "Found" is expected items returned. "Wrong" is items returned that were not expected. Model: qwen2.5:3b through Ollama on an M1 Pro, temperature 0.

I wrote both sets myself, which is the main weakness. The held-out set was written before any tuning, run once, and I did not change anything in response to it.

## Dev set (3 descriptions, 13 expected items)

| Method | Found | Wrong | Seconds per sentence |
|---|---|---|---|
| Keywords only | 5 | 1 | under 0.01 |
| Model, one item or none | 11 | 1 | 0.24 |
| Embedding shortlist, then yes or no | 3 | 0 | 1.1 |
| Keywords plus model | 12 | 2 | 0.25 |

I chose "keywords plus model" on this table.

## Held-out set (4 descriptions, 18 expected items)

| Method | Found | Wrong | Seconds per sentence |
|---|---|---|---|
| Keywords only | 8 | 3 | under 0.01 |
| Model, one item or none | 12 | 5 | 0.24 |
| Embedding shortlist, then yes or no | 6 | 0 | 1.1 |
| Keywords plus model | 14 | 7 | 0.23 |

Combining the two buys two more found items for two more wrong ones. I prefer that here because unticking a wrong item is easier than noticing a missing one.

The yes or no method is precise and misses most of the work, and it is about four times slower.

Common errors: "accounts" added to sentences that only mention a person ("members can sign up to a class"), and "A bursar can see fees but a teacher cannot" read as payments instead of permissions.
