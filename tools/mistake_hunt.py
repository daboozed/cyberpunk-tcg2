#!/usr/bin/env python3
"""Export reproducible replay decision points into a reviewable JSONL mistake-hunting corpus.

This is analysis tooling only: it does not alter agent behaviour or game rules.
Usage: python tools/mistake_hunt.py replay.json [replay2.json ...] --out out/mistakes.jsonl
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from cptcg.cards.registry import load_default
from cptcg.core.actions import Choice
from cptcg.core.engine import legal_actions
from cptcg.sim.record import Replay


def _jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return {"type": type(value).__name__, **asdict(value)}
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, (tuple, list)):
        return [_jsonable(x) for x in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    return repr(value)


def export_replay(path: Path) -> list[dict[str, Any]]:
    reg = load_default()
    replay = Replay.load(path)
    rows: list[dict[str, Any]] = []
    for step_no, (state, chosen_idx) in enumerate(replay.steps(reg)):
        if chosen_idx is None:
            break
        choice = legal_actions(state)
        options = getattr(choice, "options", ())
        if chosen_idx < 0 or chosen_idx >= len(options):
            raise ValueError(f"{path}: step {step_no}: action index {chosen_idx} outside {len(options)} options")
        rows.append({
            "schema": 1,
            "source_replay": str(path),
            "seed": replay.seed,
            "step": step_no,
            "turn": getattr(state, "turn", None),
            "player": getattr(choice, "player", getattr(state, "active", None)),
            "choice_kind": _jsonable(getattr(choice, "kind", None)),
            "chosen_index": chosen_idx,
            "chosen_action": _jsonable(options[chosen_idx]),
            "options": [_jsonable(x) for x in options],
            "winner": replay.winner,
            "end_reason": replay.end_reason,
            "agents": list(replay.agents),
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("replays", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with args.out.open("w", encoding="utf-8") as f:
        for replay_path in args.replays:
            rows = export_replay(replay_path)
            for row in rows:
                f.write(json.dumps(row, sort_keys=True) + "\n")
            count += len(rows)
    print(f"exported {count} decision points from {len(args.replays)} replay(s) to {args.out}")


if __name__ == "__main__":
    main()
