from never_guess import DEMO_DOCS, ask


def test_answers_with_citation():
    r = ask("How many days of paid leave do employees get?", DEMO_DOCS)
    assert r["status"] == "answered"
    assert "20 days" in r["answer"]
    assert r["citations"][0]["doc_id"] == "handbook"


def test_flags_conflicting_sources():
    r = ask("Within how many days can customers request a refund?", DEMO_DOCS)
    assert r["status"] == "conflict"
    assert r["answer"] is None
    assert {c["doc_id"] for c in r["citations"]} >= {"policy-v2", "support-faq"}


def test_abstains_without_evidence():
    r = ask("What is the CEO's home address?", DEMO_DOCS)
    assert r["status"] == "abstain"
    assert r["answer"] is None
    assert r["citations"] == []


def test_trace_replays_full_decision():
    r = ask("How many days of paid leave do employees get?", DEMO_DOCS)
    assert [t["kind"] for t in r["trace"]] == ["question", "evidence", "verdict"]
    assert [t["agent"] for t in r["trace"]] == ["intake", "evidence", "reviewer"]


def test_abstains_on_near_miss_topic():
    # Only "paid leave" is documented; "sick days" must not borrow it.
    r = ask("How many sick days do employees get?", DEMO_DOCS)
    assert r["status"] == "abstain"
    assert r["answer"] is None
