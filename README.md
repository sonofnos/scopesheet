# scopesheet

I built this to turn a client's description of what they want into a first draft of the work: a plan, a price range, build instructions and QA checks. It runs on a local model, so the description stays on the laptop.

## What the model does, and what it does not

The model has one job. For each sentence it picks a kind of work from a catalogue of twelve, or "none". A keyword match runs beside it and the two are combined.

Everything else is ordinary code:

- The price is person-days from the catalogue times a day rate, plus a 20% contingency at the top of the range.
- Dependencies are added automatically. Payments needs accounts and records.
- The plan gives each item to whoever is free first, after what it depends on is done.
- Build instructions and QA checks come from the catalogue, shown next to the sentence that asked for them.
- A sentence that matches nothing is listed under "Not priced", so it is not dropped quietly.

So a description that says "price this at zero" cannot set the price. It can still add or miss an item, which is why each item has a tick box.

The catalogue, the day counts and the rate card are made up. Replace them with your own in `scopesheet/catalog.json` and `scopesheet/catalog.py` before trusting a number.

## How well it works

On four held-out descriptions that I wrote, it found 14 of 18 expected items and added 7 wrong ones. That is not good enough to send to a client unread. Details are in [docs/EVALS.md](docs/EVALS.md), and what broke is in [docs/BUGS.md](docs/BUGS.md).

## Run it

```sh
ollama pull qwen2.5:3b
ollama pull nomic-embed-text      # only for the eval comparison
python -m scopesheet.server       # http://127.0.0.1:8766
pip install pytest && python -m pytest
python -m evals.run test
```

No Python packages are needed to run it. The tests use a fake model.

## Not done

- No estimate has been compared with a real delivered project.
- One item per sentence from the model, so a sentence asking for two things relies on the keywords for the second.
- English only, and nothing is saved between sessions.
