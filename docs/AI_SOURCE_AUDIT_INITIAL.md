# AI Source Audit — Initial Findings

Audit branch: ai-audit/automation-bootstrap
Scope: source inspection; test execution is underway. Findings below are source-confirmed unless explicitly marked.

## Executive summary

The repository has several distinct agents and a nontrivial search/training pipeline. They are not interchangeable:
- `heuristic`: one-ply greedy previews, manually weighted board evaluation.
- `neural`: inherits the heuristic preview/search mechanics and swaps in fitted value scoring.
- `ismcts`: information-set MCTS with determinization, a value-model leaf, and priors.
- `plan`: turn-boundary planning using exhaustive bounded traversal and random-plan fallback.
- `random`: baseline agent.

This is a solid experimental foundation, but the project's own source documentation describes known horizon and preview-policy limitations. We should measure them before treating any agent as tournament-strength.

## Verified source observations

### Heuristic agent
Source: `src/cptcg/agents/heuristic.py`
- Previews each candidate on a clone and evaluates it with a manually weighted evaluator.
- Preview resolution assumes default rival responses through `_default_index`: Pass, Keep, otherwise option index 0.
- The heuristic evaluation includes Gig differential, cred, units/power/readiness, blockers, threats, hand, Eddies, face-up Legends, removed cards, deck and Gear.
- The preview resolution is intentionally stopped at the end of the agent's turn; it is not a multi-turn strategic search.
- This default response assumption is a material modeling simplification and must be quantified.

### Neural agent
Source: `src/cptcg/agents/neural.py`
- Inherits the frozen heuristic agent's choice/preview mechanics; overrides scoring rather than changing the action pipeline.
- Uses learned value/logit evaluation and its own tie-breaking.
- Consequently, improvements over heuristic are intended to isolate the evaluation function, not new search depth or policy behavior.
- Static-position/no-op choices are treated specially to prevent loops.

### ISMCTS
Source: `src/cptcg/agents/search/ismcts.py`
- Samples hidden information via determinization and searches a sequence of decisions using information-set MCTS.
- Source documentation reports that the calibrated value head is used at leaves rather than expensive full-game rollouts.
- Search horizon and iteration/time budgets are configurable.
- Source documentation describes known-list versus inferred-list modes. Inferred mode relies on public evidence and a rival prior; known-list mode is a distinct experimental condition.
- It is important to benchmark with inferred mode by default and clearly label known-list and cheating comparisons.

### Planner
Source: `src/cptcg/agents/search/plan.py`
- Searches whole-turn plans and evaluates turn-boundary positions, using a bounded exhaustive phase and a random complete-plan fallback when limits are exceeded.
- Its source documentation describes a specific delayed-reward failure of per-decision search and motivation for turn-boundary search.
- Random fallback sampling is a limitation: it is not policy-guided unless the policy is fitted and used.

### Opponent model and information
Source: `src/cptcg/learn/opponent.py`, `src/cptcg/core/view.py`, `src/cptcg/learn/features.py`
- Inferred rival-pool logic uses public evidence and RAM/colour constraints.
- The source is explicitly designed not to leak hidden opponent hand/deck identities through features.
- Determinization, known-list settings, and cheat agents must remain separate experimental labels.

### Arena and measurement
Source: `src/cptcg/learn/arena.py`, `tools/arena.py`, `src/cptcg/cli/arena.py`
- Arena design pairs seed/deck conditions and mirrors seats/deck assignments to reduce deck and seat confounding.
- The code provides a variety of measurement commands, including head-to-head, panel, exploit, delayed-reward, and generalisation (as documented by the CLI).
- Benchmark conclusions should report agent names/weights, seeds, deck pairings, mode, budget, commit SHA and result JSON. Replays are required for behavior-level analysis.

## Reproduction status

- Documented 50,000-game / 1.45-million-position training corpus and historical model results: DOCUMENTED IN `docs/learning.md`, not reproduced during this audit yet.
- Source audit above: inspected directly.
- CI execution: initiated; results pending/being inspected.
- Gameplay behavior conclusions: NOT YET MEASURED. Source-level design alone does not establish tournament performance.

## Audit priorities

1. Verify tests and simulator invariants on the audit branch; repair test/CI setup only as necessary.
2. Run small reproducible paired agent comparisons to establish baseline rates and throughput.
3. Generate representative replays/logs and measure interactions, attack targets, blocking, Gig outcomes, resource use, and idle/pass behavior.
4. Build scenario tests for delayed setup, multi-card sequences, Gig-defense thresholds, and response menus.
5. Benchmark inferred opponent mode, and separately quantify known-list/cheat upper bounds.
6. Only after the evidence, propose changes to policy/evaluation/search/training and measure each against a frozen baseline.

## Caveats

This report is an initial source audit, not a complete behavioral audit or a reproduced performance report. Hypotheses must be tested; documented results are not treated as reproduced.
