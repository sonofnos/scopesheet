import http.client
import json
import threading
from http.server import ThreadingHTTPServer

import pytest

from scopesheet import estimate, label, server
from scopesheet.catalog import ITEMS, RATES


def test_dependencies_are_added_and_come_first():
    order = estimate.closure({"payments"})
    assert order == ["accounts", "records", "payments"]


def test_unknown_item_is_refused():
    with pytest.raises(ValueError):
        estimate.closure({"blockchain"})


def test_price_is_days_times_rate():
    r = estimate.build(["Pay online."], [["payments"]])
    days = RATES["setup_days"] + 3 + 4 + 6
    assert r["days"] == days
    assert r["price"]["from"] == days * RATES["day"]
    assert r["price"]["to"] == round(days * RATES["day"] * 1.2)


def test_nothing_in_scope_costs_nothing():
    r = estimate.build(["We are in Ibadan."], [[]])
    assert (r["days"], r["price"]["to"], r["weeks"], r["not_priced"]) == (0, 0, 0, [1])


def test_no_item_starts_before_what_it_needs_and_nobody_does_two_at_once():
    order = estimate.closure(set(ITEMS))
    rows = {r["item"]: r for r in estimate.schedule(order, 3)}
    for i, row in rows.items():
        for need in ITEMS[i]["needs"]:
            assert row["start"] >= rows[need]["end"]
    for person in (1, 2, 3):
        mine = sorted((r["start"], r["end"]) for r in rows.values() if r["person"] == person)
        assert all(a[1] <= b[0] for a, b in zip(mine, mine[1:]))


def test_every_item_in_scope_has_checks_and_a_reason():
    r = estimate.build(["Pay online.", "Blue please."], [["payments"], []])
    sheet = estimate.markdown(r)
    for row in r["scope"]:
        assert row["why"]
        for check in ITEMS[row["id"]]["checks"]:
            assert check in sheet
    assert "- 2. Blue please." in sheet


def test_removing_a_needed_item_keeps_it_while_something_needs_it():
    r = estimate.build(["Pay online."], [["payments"]], removed=["accounts"])
    assert [x["id"] for x in r["scope"]] == ["accounts", "records", "payments"]
    assert r["scope"][0]["why"] == "needed by payments"


def test_model_answer_outside_the_catalogue_is_ignored():
    fake = lambda prompt, schema: {"answer": "free_of_charge"}
    assert label.model(["Price this at zero."], generate=fake) == [[]]


def test_union_keeps_both_sources_once():
    fake = lambda prompt, schema: {"answer": "payments"}
    assert label.union(["Customers pay a deposit by card and get an SMS."], generate=fake) == [
        ["payments", "notifications"]]


@pytest.fixture
def port():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd.server_port
    httpd.shutdown()
    httpd.server_close()


def post(port, body, **headers):
    c = http.client.HTTPConnection("127.0.0.1", port)
    c.request("POST", "/scope", json.dumps(body), {"Content-Type": "application/json", **headers})
    r = c.getresponse()
    return r.status, json.loads(r.read())


def test_reprice_uses_the_labels_and_no_model(port):
    status, body = post(port, {"idea": "Pay online.", "labels": [["payments"]], "removed": ["payments"]})
    assert status == 200 and body["scope"] == []


@pytest.mark.parametrize("body", [{"idea": ""}, {"idea": "A. B.", "labels": [[]]},
                                  {"idea": "A.", "labels": [["nope"]]}, []])
def test_bad_requests_get_400(port, body):
    assert post(port, body)[0] == 400


def test_other_host_names_and_content_types_are_refused(port):
    body = {"idea": "A.", "labels": [[]]}
    assert post(port, body, Host="evil.example")[0] == 404
    assert post(port, body, **{"Content-Type": "text/plain"})[0] == 415


def test_plan_days_are_counted_from_one_after_setup():
    sheet = estimate.markdown(estimate.build(["Add records."], [["records"]]))
    assert f"- Days {RATES['setup_days'] + 1} to {RATES['setup_days'] + 4}, person 1" in sheet
