"""Price, plan and briefs. No model is involved anywhere in this file."""
import math

from .catalog import ITEMS, RATES


def closure(chosen):
    """Chosen items plus everything they depend on, in build order."""
    order = []

    def add(i):
        if i not in ITEMS:
            raise ValueError(f"unknown item: {i}")
        for need in ITEMS[i]["needs"]:
            add(need)
        if i not in order:
            order.append(i)

    for i in ITEMS:  # catalogue order, so the same scope always gives the same plan
        if i in chosen:
            add(i)
    for i in chosen:
        if i not in ITEMS:
            raise ValueError(f"unknown item: {i}")
    return order


def schedule(order, team):
    """Give each item to whoever is free first, never before what it needs is done."""
    free, done, rows = [RATES["setup_days"]] * team, {}, []
    for i in order:
        ready = max((done[n] for n in ITEMS[i]["needs"]), default=RATES["setup_days"])
        who = min(range(team), key=lambda w: (max(free[w], ready), w))
        start = max(free[who], ready)
        done[i] = free[who] = start + ITEMS[i]["days"]
        rows.append({"item": i, "person": who + 1, "start": start, "end": done[i]})
    return rows


def money(days):
    return round(days * RATES["day"])


def build(sents, labels, added=(), removed=()):
    evidence = {}
    for n, (sentence, items) in enumerate(zip(sents, labels), 1):
        for i in items:
            evidence.setdefault(i, []).append(n)
    chosen = (set(evidence) | set(added)) - set(removed)
    order = closure(chosen)
    rows = schedule(order, RATES["team"]) if order else []
    days = RATES["setup_days"] + sum(ITEMS[i]["days"] for i in order) if order else 0
    scope = []
    for i in order:
        why = ("sentence " + ", ".join(map(str, evidence[i])) if i in evidence
               else "added by hand" if i in added
               else "needed by " + ", ".join(j for j in order if i in ITEMS[j]["needs"]))
        scope.append({"id": i, "name": ITEMS[i]["name"], "days": ITEMS[i]["days"], "why": why,
                      "sentences": evidence.get(i, [])})
    return {
        "sentences": sents,
        "scope": scope,
        # Nothing the client said is dropped quietly: whatever matched no item is listed.
        "not_priced": [n for n, items in enumerate(labels, 1) if not items],
        "days": days,
        "price": {"currency": RATES["currency"], "from": money(days),
                  "to": money(days * (1 + RATES["contingency"]))},
        "weeks": math.ceil(max((r["end"] for r in rows), default=0) / 5),
        "plan": rows,
    }


def markdown(result):
    s, p = result["sentences"], result["price"]
    out = ["# Scope sheet (draft, needs a person to check it)", "",
           f"Price: {p['currency']} {p['from']:,} to {p['to']:,}. {result['days']} person-days, "
           f"about {result['weeks']} weeks with {RATES['team']} people.", "", "## Plan", ""]
    out += [f"- Days {r['start'] + 1} to {r['end']}, person {r['person']}: {ITEMS[r['item']]['name']}"
            for r in result["plan"]]
    out += ["", "## Not priced", "", "Read these with the client before quoting.", ""]
    out += [f"- {n}. {s[n - 1]}" for n in result["not_priced"]] or ["- Nothing."]
    out += ["", "## Build instructions and QA brief"]
    for row in result["scope"]:
        item = ITEMS[row["id"]]
        out += ["", f"### {item['name']} ({row['why']})", ""]
        out += [f"> {n}. {s[n - 1]}" for n in row["sentences"]]
        out += ["", "Build:"] + [f"- {b}" for b in item["build"]]
        out += ["", "Check:"] + [f"- [ ] {c}" for c in item["checks"]]
    return "\n".join(out) + "\n"
