# AI mistake-hunting workflow

This branch starts a decision-level failure corpus without changing the game rules or agent defaults.

## Capture reproducible decisions

After a simulation or manual game has produced a replay:

```bash
python tools/mistake_hunt.py out/replays/game.json --out out/mistakes/decisions.jsonl
```

For several replays, pass each replay path and the same `--out`. The tool exports every decision point: seed, turn, decision owner/kind, selected option index, selected action, and the legal alternatives. This makes each decision reproducible and inspectable rather than relying on screenshots or a remembered game state.

## Review and label

The export is deliberately not an automatic judgement of "mistake". Reviewers should add separate labels and notes to a derived copy (not overwrite the immutable export), such as:

- missed-lethal
- resource-waste
- weak-defense
- race-miscalculation
- gig-threat-miscalculation
- delayed-payoff
- hidden-information-leak
- rules-engine-or-card-script-suspect

Labels should cite the replay and step. Confirm engine/rules correctness before blaming the agent. Do not tune a heuristic against a single anecdotal position.

## Promotion gate

Any proposed AI change must:
1. preserve replay determinism and legality;
2. be tested against Plan:32 using matched seed/deck/seat conditions;
3. report confidence intervals and discordant paired outcomes;
4. improve at least one pre-registered failure family without material regressions elsewhere;
5. be reverted or kept experimental if evidence is inconclusive.

The first task is to collect a varied sample of replay decisions and annotate the recurring failure categories. This tool is an analysis aid; it is not itself a gameplay improvement.
