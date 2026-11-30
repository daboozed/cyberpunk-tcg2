#!/usr/bin/env python3
"""Paired seed-by-position analysis for delayed-reward agent JSON artifacts."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def exact_binomial_two_sided(a: int, b: int) -> float:
    """Exact two-sided sign/McNemar p-value for paired discordant outcomes."""
    n = a + b
    if n == 0:
        return 1.0
    m = min(a, b)
    tail = sum(math.comb(n, k) for k in range(m + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def _family(position_id: str) -> str:
    for prefix in (
        "card-semantics", "defensive-setup", "steal-threshold", "gig-shaping",
        "sell-to-afford", "recursion-trade", "removal-first", "play-around",
        "legend-call", "defend", "dice", "race",
    ):
        if position_id.startswith(prefix + "-") or position_id == prefix:
            return prefix
    return position_id.split("-", 1)[0]


def _rows_by_id(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise ValueError("delayed JSON must contain a rows list")
    mapped = {row["id"]: row for row in rows}
    if len(mapped) != len(rows):
        raise ValueError("duplicate position IDs")
    return mapped


def compare(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Return aligned paired outcomes for two delayed-suite JSON payloads."""
    ar, br = _rows_by_id(a), _rows_by_id(b)
    if ar.keys() != br.keys():
        raise ValueError("position IDs differ between artifacts")
    overall = {k: 0 for k in ("both", "a_only", "b_only", "neither")}
    fam: dict[str, dict[str, int]] = {}
    horizons: dict[str, dict[str, int]] = {}
    solved_a = solved_b = 0
    trial_count = 0
    for pid in ar:
        ra, rb = ar[pid], br[pid]
        if ra.get("max_turns") != rb.get("max_turns"):
            raise ValueError(f"horizon mismatch for {pid}")
        da, db = ra.get("detail"), rb.get("detail")
        if not isinstance(da, list) or not isinstance(db, list):
            raise ValueError(f"missing per-seed detail for {pid}")
        ma, mb = {x["seed"]: x["won"] for x in da}, {x["seed"]: x["won"] for x in db}
        if ma.keys() != mb.keys():
            raise ValueError(f"seed mismatch for {pid}")
        if len(ma) != len(da) or len(mb) != len(db):
            raise ValueError(f"duplicate seed for {pid}")
        f, h = _family(pid), str(ra["max_turns"])
        fam.setdefault(f, {k: 0 for k in overall})
        horizons.setdefault(h, {k: 0 for k in overall})
        solved_a += int(sum(ma.values()) == len(ma))
        solved_b += int(sum(mb.values()) == len(mb))
        for seed in ma:
            wa, wb = bool(ma[seed]), bool(mb[seed])
            key = "both" if wa and wb else "a_only" if wa else "b_only" if wb else "neither"
            overall[key] += 1
            fam[f][key] += 1
            horizons[h][key] += 1
            trial_count += 1
    return {
        "agent_a": a.get("agent", "A"),
        "agent_b": b.get("agent", "B"),
        "trials": trial_count,
        **overall,
        "a_wins": overall["both"] + overall["a_only"],
        "b_wins": overall["both"] + overall["b_only"],
        "a_solved_positions": solved_a,
        "b_solved_positions": solved_b,
        "discordant": overall["a_only"] + overall["b_only"],
        "exact_p": exact_binomial_two_sided(overall["a_only"], overall["b_only"]),
        "families": fam,
        "horizons": horizons,
    }


def render(result: dict[str, Any]) -> str:
    a, b = result["agent_a"], result["agent_b"]
    lines = [
        f"Paired delayed-suite comparison: {a} vs {b}",
        f"Trials: {result['trials']}; both={result['both']}, {a}-only={result['a_only']}, "
        f"{b}-only={result['b_only']}, neither={result['neither']}",
        f"Wins: {a}={result['a_wins']}, {b}={result['b_wins']}; "
        f"fully solved positions: {a}={result['a_solved_positions']}, "
        f"{b}={result['b_solved_positions']}",
        f"Exact two-sided paired p={result['exact_p']:.6g}",
        "", "Family breakdown (paired outcomes):", "family | both | A only | B only | neither",
    ]
    for family, v in sorted(result["families"].items()):
        lines.append(f"{family} | {v['both']} | {v['a_only']} | {v['b_only']} | {v['neither']}")
    lines.extend(["", "Horizon breakdown:", "horizon | both | A only | B only | neither"])
    for h, v in sorted(result["horizons"].items()):
        lines.append(f"{h} | {v['both']} | {v['a_only']} | {v['b_only']} | {v['neither']}")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("agent_a_json", type=Path)
    ap.add_argument("agent_b_json", type=Path)
    ap.add_argument("--json-out", type=Path, help="write the machine-readable paired result")
    args = ap.parse_args()
    a, b = json.loads(args.agent_a_json.read_text()), json.loads(args.agent_b_json.read_text())
    result = compare(a, b)
    print(render(result))
    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
