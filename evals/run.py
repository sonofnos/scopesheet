"""python -m evals.run dev|test"""
import json
import sys
import time
from pathlib import Path

from scopesheet.label import METHODS


def score(cases, method):
    hit = extra = missed = 0
    start = time.time()
    for case in cases:
        got = method([s["text"] for s in case["sentences"]])
        for sentence, items in zip(case["sentences"], got):
            want, have = set(sentence["items"]), set(items)
            hit += len(want & have)
            extra += len(have - want)
            missed += len(want - have)
    n = sum(len(c["sentences"]) for c in cases)
    return {"found": hit, "expected": hit + missed, "wrong": extra,
            "seconds_per_sentence": round((time.time() - start) / n, 2)}


if __name__ == "__main__":
    cases = json.loads(Path(__file__).with_name(sys.argv[1] + ".json").read_text())
    for name, method in METHODS.items():
        print(name, score(cases, method))
