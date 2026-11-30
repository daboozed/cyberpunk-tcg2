from tools.audit_compare_delayed import compare, exact_binomial_two_sided


def payload(agent, wins):
    rows = []
    for pid, horizon, outcomes in wins:
        rows.append({"id": pid, "max_turns": horizon, "detail": [
            {"seed": i, "won": x} for i, x in enumerate(outcomes)
        ]})
    return {"agent": agent, "rows": rows}


def test_paired_counts_and_family_horizon():
    a = payload("A", [("gig-shaping-one", 1, [1, 1, 0]), ("play-around-two", 2, [1, 0, 0])])
    b = payload("B", [("gig-shaping-one", 1, [1, 0, 0]), ("play-around-two", 2, [0, 1, 0])])
    r = compare(a, b)
    assert (r["both"], r["a_only"], r["b_only"], r["neither"]) == (1, 2, 1, 2)
    assert r["families"]["gig-shaping"]["a_only"] == 1
    assert r["horizons"]["2"]["b_only"] == 1
    assert r["discordant"] == 3


def test_exact_binomial():
    assert exact_binomial_two_sided(0, 0) == 1.0
    assert exact_binomial_two_sided(1, 1) == 1.0
    assert exact_binomial_two_sided(3, 0) == 0.25


def test_mismatch_rejected():
    a = payload("A", [("x", 1, [1])])
    b = payload("B", [("y", 1, [1])])
    try:
        compare(a, b)
    except ValueError as e:
        assert "position IDs differ" in str(e)
    else:
        raise AssertionError("mismatch not rejected")
