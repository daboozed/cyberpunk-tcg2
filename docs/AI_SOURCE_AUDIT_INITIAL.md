# AI Source Audit — Initial measured baseline

Audit branch: `ai-audit/automation-bootstrap`

## Verified CI

Commit `c5ce8bd1aec493366e46d412c663f12688da5e4a`:
- Test workflow `46312076818`: **success** — pytest, golden-game reproducibility, and 40-game fuzz/invariant run all passed.
- Benchmark workflow `46312076908`: **success** — benchmark commands completed and JSON artifact uploaded.

## Baseline measurements

### Heuristic vs random (48 games; 4 sampled deck pairings; mirrored seats and swapped decks)

- Heuristic: **91.7%** (48 games), 95% Wilson interval 80.4–96.7%.
- Random: 8.3%.
- Average game length: 11.6 turns.
- 46 games ended at seven Gigs, 2 at overtime.
- Pairings: built vs built-b 100%; built vs explorer 75%; Sample Gangers vs random 91.7%; random vs random-b 100%.
- This sample is small and conditional on four sampled pairings; the run's between-pairing interval was 72.9–100%, and is the more relevant uncertainty for agent strength.

### Frozen panel (6 fixed deck pairings, 60 games each, 360 total)

- Random legal-play baseline: 93.6% vs the frozen panel.
- Heuristic: **50.0% vs itself**, as expected for self-play.
- Panel digest: `a1832d477c27193f`; deck digest `1b1799dbc029a6b7`.

The random-agent panel score is a warning that the frozen panel contains matchup/deck configurations where the random legal-play agent is very strong (and the panel result is not evidence that random is generally stronger). This deserves investigation by inspecting panel decklists and game-ending patterns.

## Source-confirmed agent architecture findings

- `heuristic`: greedy clone-preview, manual evaluation, default policy for assumed rival reactions; no multi-turn strategic search.
- `neural`: same preview/action framework, replacing the manual evaluator with fitted value scoring.
- `ismcts`: hidden-information determinization plus information-set MCTS.
- `plan`: bounded whole-turn plan search, with random whole-plan fallback when the exhaustive budget is exhausted.
- These structural distinctions need matched benchmark comparisons before a performance ranking can be claimed.

## Next measurement run

Expanded CI benchmark (triggered by subsequent commit) evaluates:
- Frozen panel: heuristic, neural, ISMCTS budget 32, plan budget 32.
- Delayed-reward suite: heuristic, neural, ISMCTS 32, plan 32.
- Balanced heuristic vs random baseline.

## Audit limits

This is not yet a complete audit of tournament-strength behavior. The next phase is matched comparisons, delayed-reward results, and behavior/replay analysis. No gameplay logic was changed in this audit branch.
