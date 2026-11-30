#!/usr/bin/env python3
"""Compare the heuristic against a truly uniform legal-option control on the frozen panel."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("CPTCG_AGENT_PLUGINS", "random_baseline_plugin")

from cptcg.cards.registry import load_default  # noqa: E402
from cptcg.learn.arena import head_to_head, load_panel, panel_pairings, render_head_to_head  # noqa: E402


def main() -> None:
    reg = load_default()
    panel = load_panel(ROOT / "data" / "arena" / "panel.json")
    pairings = panel_pairings(reg, panel)
    proto = panel["protocol"]
    result = head_to_head(
        reg, "heuristic", "random-unbiased", pairings,
        games_per_pairing=proto["games_per_pair"], seed=proto["seed"],
        workers=1, sprt=None, deck_seed=0, swap_decks=True,
    )
    data = result.to_json()
    data["panel_digest"] = panel["digest"]
    data["decks_digest"] = panel["decks_digest"]
    data["frozen_on"] = panel["frozen_on"]
    data["panel_protocol"] = proto
    out = ROOT / "out" / "random-baseline"
    out.mkdir(parents=True, exist_ok=True)
    (out / "heuristic_vs_random-unbiased.json").write_text(
        json.dumps(data, indent=2) + "\\n", encoding="utf-8")
    note = ("Exact frozen-panel decklists and protocol; comparator is uniform over every legal "
            "option, including EndTurn. The shipping random agent is unchanged.")
    print(render_head_to_head(result, note=note))


if __name__ == "__main__":
    main()
