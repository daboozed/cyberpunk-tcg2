# AI Source Audit — measured baseline and expanded comparison

Audit branch: `ai-audit/automation-bootstrap`

## Verified CI

- Initial test workflow `46312076818` on commit `c5ce8bd1aec493366e46d412c663f12688da5e4a`: **success** — pytest, golden-game reproducibility, and 40-game fuzz/invariant run passed.
- Expanded benchmark workflow `46312802457` on commit `1503296f602d4d24591e18b5762c9ac703f71e33`: **success**. All nine benchmark JSON files were uploaded in artifact `ai-audit-benchmark` (artifact ID `15331829464`).
- Test workflow `46312802466`: the initial attempt was cancelled during dependency installation by concurrency. The rerun installed dependencies and started pytest, but was subsequently cancelled when the audit-document push superseded it under the workflow's `cancel-in-progress` branch concurrency setting. Golden-game and fuzz steps did not run; no test failure was reported, but this is **not a pass**. The last verified test-suite pass remains `46312076818` on the earlier commit `c5ce8bd1aec493366e46d412c663f12688da5e4a`. The GitHub connector did not expose a run ID for any later push-triggered test run.

## Balanced baseline: heuristic vs random

48 games across four sampled deck pairings, with mirrored seats and swapped deck assignments:

- Heuristic: **44/48 (91.7%)**, 95% Wilson interval 80.4–96.7%.
- Random: 4/48 (8.3%).
- Average game length: 11.6 turns; 46 ended at seven Gigs and 2 at overtime.
- Pairings: built vs built-b 100%; built vs explorer 75%; Sample Gangers vs random 91.7%; random vs random-b 100%.
- The between-pairing interval was 72.9–100%; this is the more relevant uncertainty because the sample covers only four pairings.

## Frozen-panel comparison

Protocol: six fixed deck pairings, 60 games per pairing (15 seeds, each mirrored across seats and deck assignments), 360 games per comparison. All candidates use the same frozen panel and deck digests: panel `a1832d477c27193f`, decks `1b1799dbc029a6b7`. These are conditional results on this fixed panel, not general tournament-strength estimates.

| Agent | vs random legal-play | vs frozen heuristic |
|---|---:|---:|
| Heuristic | 337/360 (93.6%) | 180/360 (50.0%, self-play) |
| Neural | 348/360 (96.7%) | 298/360 (82.8%) |
| ISMCTS:32 | 354/360 (98.3%) | 305/360 (84.7%) |
| Plan:32 | 354/360 (98.3%) | 303/360 (84.2%) |

Against the heuristic, the 95% Wilson intervals and per-pairing cluster intervals were:

| Agent | Wilson interval | Pair-cluster interval |
|---|---:|---:|
| Neural | 78.5–86.3% | 77.6–87.9% |
| ISMCTS:32 | 80.6–88.1% | 80.8–88.6% |
| Plan:32 | 80.0–87.6% | 77.2–91.1% |

Interpretation:

- All three search/value variants beat the frozen one-ply heuristic decisively on this fixed panel, at roughly 83–85% of games.
- The small differences between neural, ISMCTS, and plan are **not established as a ranking**: their intervals overlap and this was not a direct candidate-v-candidate experiment.
- Scores against random are near ceiling and do not discriminate well among these agents.
- The fixed panel has only six pairings, including random deck configurations. Treat these as a comparison against the specific frozen baseline and panel, not a tournament prediction.

## Delayed-reward suite

The frozen suite contains 132 positions (109 horizon-1 and 23 horizon-2), 16 trials per position for each agent (2,112 trials per agent). Position sources: 93 proposed, 15 proposed card-semantics, 12 proposed dice-family, 11 hand-built, and 1 position mined from heuristic self-play.

The suite was deliberately selected against the frozen heuristic, which therefore scores zero on these seeds by construction. A win is confirmed by playing the chosen turn and the opponent's full reply using the frozen heuristic. This is a targeted test of delayed tactical rewards, not a representative game win-rate sample.

| Agent | Trial wins | Trial win rate | Fully solved positions* |
|---|---:|---:|---:|
| Heuristic | 0/2,112 | 0.0% | 0/132 |
| Neural | 488/2,112 | 23.1% | 28/132 |
| ISMCTS:32 | 566/2,112 | 26.8% | 30/132 |
| Plan:32 | 1,303/2,112 | 61.7% | 62/132 |
| Uniform random floor | 160/2,112 | 7.6% | — |

`Fully solved` means the agent won all 16 trials for that position.

Horizon split (trial wins and fully solved positions):

| Agent | Horizon 1 (109 positions) | Horizon 2 (23 positions) |
|---|---:|---:|
| Heuristic | 0/1,744 (0%; 0 solved) | 0/368 (0%; 0 solved) |
| Neural | 376/1,744 (21.6%; 21 solved) | 112/368 (30.4%; 7 solved) |
| ISMCTS:32 | 432/1,744 (24.8%; 23 solved) | 134/368 (36.4%; 7 solved) |
| Plan:32 | 1,082/1,744 (62.0%; 52 solved) | 221/368 (60.1%; 10 solved) |
| Random floor | 120/1,744 (6.9%) | 40/368 (10.9%) |

Interpretation:

- **Plan:32 is the clear leader on this targeted suite**, winning 61.7% of trials and fully solving 62 positions. Neural and ISMCTS are much better than the heuristic baseline but substantially behind plan search here.
- The result aligns with the architecture: plan search evaluates complete-turn sequences at turn boundaries, while the one-ply heuristic/neural evaluator and ISMCTS are more vulnerable to setup moves whose payoff appears later in the turn. This is evidence for the whole-turn search approach on these cases, not proof that it is universally stronger.
- Plan:32 is not perfect: it fails 70 positions to the 16/16 definition, and still loses or fails many individual trials. The unsolved cases are the next diagnostic target.

## Source-confirmed architecture

- `heuristic`: greedy clone-preview with handcrafted evaluation and default assumptions for rival reactions; no multi-turn strategic search.
- `neural`: inherits the same preview/action framework, replacing manual weights with fitted value scoring.
- `ismcts`: hidden-information determinization plus information-set MCTS, using the value model at sampled leaves.
- `plan`: bounded whole-turn plan search. It exhaustively explores own-turn branches until budget limits, then samples complete plans as fallback; the budget-32 delayed-suite result is substantially stronger than the other tested variants in this suite.

## Conclusions and next work

This audit has verified that the current search variants substantially outperform the frozen one-ply heuristic on the fixed panel, and that complete-turn plan search is especially effective on the deliberately delayed-reward suite. No gameplay logic was changed during this audit.

Next experiments should:
1. Run direct, paired candidate-v-candidate comparisons across a larger held-out panel rather than infer an ordering from overlapping intervals against one baseline.
2. Replay and categorize the 70 plan:32 unsolved positions, especially the 23 horizon-2 positions and multi-step setup/race/defense cases.
3. Measure generalization on deck pairings not used by the frozen panel, and report seat, deck, and matchup effects.
4. Only then consider evidence-backed gameplay-agent changes, followed by matched retests and CI.

These results are **not** a claim of tournament or national-level strength. The benchmark is a controlled diagnostic, with fixed-panel and suite-selection limitations documented above.


## Follow-up diagnostic (branch head 061eb91; benchmark still running)

### The apparent frozen-panel random anomaly

The 93.6% frozen-panel heuristic score against the `random` policy is not evidence of a benchmark defect by itself. It is 337/360 wins (95% Wilson 90.6–95.7%; six pairing rates 90.0–98.3%). The smaller balanced baseline was 44/48 (91.7%, Wilson 80.4–96.7%); these intervals overlap, so the difference is compatible with sampling variation. The fixed panel's random deck labels refer to stored decklists, not to the opponent policy.

Source inspection confirms `RandomAgent` is not fully uniform: when a MAIN menu has `EndTurn` as its first option and more than one option, it avoids ending the turn 90% of the time and chooses among the other options. Otherwise it chooses uniformly. The original panel result was therefore against a random-action policy with an action-seeking bias, not against uniform choice across every legal action.

A benchmark-only `random-unbiased` control was added outside the shipping agents and tested on the **same frozen panel**, protocol, seeds and decklists: 355/360 wins (98.6%; 95% Wilson 96.8–99.4%; pairing-cluster interval 97.3–99.9%; 175/180 decisive pairs), with per-pairing rates 96.7–100.0%. Run 46337027746 succeeded and its JSON artifact 15340372016 was downloaded and validated; panel digest `a1832d477c27193f`, deck digest `1b1799dbc029a6b7`. The existing biased `random` comparator yielded 337/360 (93.6%) on that same panel. This difference is consistent with the existing random policy being a more action-seeking, somewhat tougher control than uniform legal-option selection; it is not evidence of a seat-mirroring or scoring defect. The diagnostic plugin is isolated under `tools/`; the shipping random agent was not changed.

### Plan:32 failure distribution

The delayed suite remains a selected diagnostic (not a game-level win-rate estimate). Plan:32 won 1,303/2,112 trials (61.7%) and fully solved 62/132 positions (16/16 trials each). Thirty positions yielded zero wins; forty were partial; 62 were fully solved. By horizon, it won 1,082/1,744 (62.0%) on horizon 1 and 221/368 (60.1%) on horizon 2, fully solving 52/109 and 10/23 respectively.

The weakest families by trial win rate were gig-shaping (34/144, 23.6%; 1/9 fully solved) and play-around (63/192, 32.8%; 1/12 fully solved). Stronger families included sell-to-afford (187/224, 83.5%; 9/14 solved), race (144/192, 75.0%; 9/12), removal-first (107/144, 74.3%; 4/9), and dice (135/192, 70.3%; 8/12). These family sizes are uneven and not independent samples; use them to prioritize replay review, not to rank deck archetypes.

### Controlled candidate-width experiment in progress

Commit `061eb91857c7a42304bf1252fffc898635a56f45` adds `plan-wide:32`, a 16-plan shortlist instead of the standard 8, with other PlanAgent settings held constant, plus a 360-game matched `plan-wide:32` vs `plan:32` comparison and the additional delayed suite row. This is a tuning experiment only; it is not accepted as an improvement before the run completes and its matched results are reviewed. Tests workflow `46331574064` on this commit passed pytest, golden-game reproducibility, and the 40-game fuzz/invariant run. Benchmark workflow `46331574013` is still in progress; its results are not yet verified.


## Super-agent integration verification (branch head `ba930463`)

The audit branch now exposes `super` as a registered `IsmctsAgent` subclass. Its configuration is 384 ISMCTS iterations, maximum depth 40, PUCT coefficient 1.35, six plan candidates, whole-turn proposal budget 24, and plan-prior mass 0.35. Source inspection confirms these plan-guidance settings are active: on the first MAIN search of each turn, the inherited ISMCTS root invokes `PlanAgent._propose`, takes the first actions from the candidate lines, and mixes 35% of the root prior mass across those actions. The search still selects the action; this is guidance rather than a separate forced-plan player.

CI run **46344510029** on `ba9304632fb051cfda24ace18c979016bc819a78` passed all three gates: pytest, golden-game reproducibility, and the 40-game whole-pool fuzz/invariant run. This verifies registration/configuration plumbing and branch health, **not Super's playing strength**. The benchmark workflow does not yet include `super`, and no matched win-rate or delayed-suite result for Super is claimed here.

### Completed candidate-width experiment (run 46331574013; commit 061eb91)

The 16-candidate shortlist (`plan-wide:32`) completed the frozen panel, the matched 360-game head-to-head, and the full delayed suite. Artifact `ai-audit-benchmark` (15344832641) was downloaded and inspected.

- Frozen-panel score against the random comparator: Plan:32 **354/360 (98.3%)**; Plan-wide:32 **354/360 (98.3%)**. These are near-ceiling controls, not discriminating evidence.
- Direct matched `plan-wide:32` vs `plan:32`: **177/360 (49.2%)**, 25 discordant paired games, 11 paired wins, verdict `off`; Wilson interval 44.0–54.3% and deck-pair cluster interval 46.3–52.0%. No general-panel advantage is established.
- Delayed suite: Plan:32 **1,303/2,112 (61.7%)**, 62/132 fully solved; Plan-wide:32 **1,343/2,112 (63.6%)**, also 62/132 fully solved. The wide shortlist gains 40 trial wins (1.9 percentage points) but does not add a fully solved position.
- A paired seed-by-position analysis found 43 wide wins versus 3 narrow wins across 2,112 matched trials (46 discordant trials), and 14 of the 16 positions with any changed outcomes had positive net change while 2 had negative net change (cluster-level sign test over these changed positions: two-sided p=0.0042). This is evidence of a targeted-suite improvement, but the suite is selected and not representative of general play.
- Runtime for the frozen-panel run increased from 657.6 seconds (Plan:32) to 894.6 seconds (Plan-wide:32), approximately 36% for this workload. The wider shortlist is therefore retained as an experimental option, not adopted as the default.

### Completed PlanDeep experiment (run 46352787235; branch head 97f20ede)

The benchmark completed all three stages and artifact `ai-audit-plan-deep` (15352160606) was downloaded and inspected. PlanDeep is Plan:32 with `lookahead=2`, replaying its candidate through two of its own future turns under the fixed policy before scoring.

- Frozen panel: PlanDeep:32 beat the frozen heuristic **86.4% (311/360)**, and uniform random **98.1% (353/360)**. This panel score is higher than Plan:32's previously reported panel score but is not a direct matched comparison and cannot establish an advantage.
- Matched general-panel experiment: PlanDeep:32 vs Plan:32 **49.2% (177/360)**, Wilson 44.0–54.3%; per-pairing mean 49.2% with a 44.2–54.1% t interval across six sampled pairings. Only **18/39 discordant pairs** favoured PlanDeep (46.2%). This does not establish an advantage.
- Delayed suite: PlanDeep:32 won **1,253/2,112 (59.3%)** and fully solved 58/132 positions, compared with Plan:32 **1,303/2,112 (61.7%)** and 62/132 solved.
- Paired seed-by-position analysis of those two delayed artifacts: both won 1,221 trials; PlanDeep-only 32; Plan-only 82; neither 777. Across positions, PlanDeep had a higher per-position win count on 5, Plan:32 on 25, and 102 tied. A two-sided position-level sign test on the 30 non-tied positions gives p=0.000325. This cluster-aware direction agrees with the raw paired outcome counts, which must not be treated as independent trials.
- The notable family trade-off: PlanDeep gains on gig-shaping (45/144 vs 34/144, including 16 Deep-only and 5 Plan-only matched outcomes), but loses on play-around (32/192 vs 63/192, 0 Deep-only and 31 Plan-only), dice (124/192 vs 135/192), defence (113/208 vs 124/208), and legend-call (89/176 vs 97/176).

The two-own-turn lookahead was **not accepted as a default improvement**: the matched general-panel result is neutral/inconclusive and the selected delayed suite is worse overall, with the per-position comparison favouring Plan:32. These results show that simply extending the fixed-policy horizon is not a reliable improvement. The main recurring weakness in plan search is the play-around family, not a lack of lookahead alone.


### Super:32 measured audit (run 46356032716; branch head 2ba1b149)

Artifact `ai-audit-super` (15349417304) was downloaded and its JSON inspected. These measurements explicitly use `super:32` — **32 iterations**, not the registered Super default of 384. They therefore test the root-guidance mechanism at a constrained budget, not the full interactive configuration.

- Frozen panel: Super:32 beat the frozen heuristic **307/360 (85.3%)**, Wilson 81.2–88.6%, across the same six deck pairings. The comparable prior ISMCTS:32 panel score was 305/360 (84.7%); that small difference is not evidence of a strength gain. Against the random legal-play control, Super:32 scored **352/360 (97.8%)**, which is near ceiling and not discriminating.
- Direct matched comparison: **Super:32 vs ISMCTS:32 was 184/360 (51.1%)**; 38 paired seeds were discordant and Super won 21 of those (55.3%). Wilson interval 46.0–56.2%, deck-pair cluster interval 47.9–54.4%. This is inconclusive; the root guidance did not establish a measurable advantage at 32 iterations.
- Delayed suite: Super:32 won **651/2,112 (30.8%)** and fully solved **30/132** positions. Horizon 1: 470/1,744 (27.0%), 22 solved; horizon 2: 181/368 (49.2%), 8 solved. By contrast, Plan:32's previously verified score is 1,303/2,112 (61.7%), 62/132 solved (52 horizon-1 and 10 horizon-2).

Interpretation: root-prior guidance is registered and active, but these budget-32 measurements do **not** demonstrate that Super:32 improves on ISMCTS:32 or that it recovers the delayed-reward performance of full-turn Plan:32. The result is not a reason to increase root plan mass or to promote Super as the audit's strongest agent. A full-budget Super:384 matched experiment is still needed before judging its interactive configuration; the delayed suite remains a selected, frozen-policy diagnostic.

No gameplay change was accepted from this result.


### Paired delayed-suite comparison: Super:32 against Plan:32

Both delayed-suite artifacts were run with the same 132 positions and 16 seeds per position. Pairing each seed's result across the two agents gives 2,112 matched trials: **Plan:32-only wins 732, Super:32-only wins 80, both win 571, both fail 729**. This is a large, targeted-suite difference, not a general game-level strength estimate.

The family aggregates show where the root-guided MCTS still misses complete-turn tactical lines:

| Family | Super:32 | Plan:32 | Plan-only wins / Super-only wins (matched) |
|---|---:|---:|---:|
| Gig shaping | 9/144 (6.2%) | 34/144 (23.6%) | 29 / 4 |
| Play-around | 17/192 (8.9%) | 63/192 (32.8%) | 54 / 8 |
| Race | 44/192 (22.9%) | 144/192 (75.0%) | 100 / 0 |
| Dice | 45/192 (23.4%) | 135/192 (70.3%) | 106 / 16 |
| Defend | 32/208 (15.4%) | 124/208 (59.6%) | 92 / 0 |
| Sell-to-afford | 124/224 (55.4%) | 187/224 (83.5%) | 66 / 3 |
| Legend-call | 58/176 (33.0%) | 97/176 (55.1%) | 59 / 20 |

The largest measured gaps are race, dice manipulation, defence/reactive play, and play-around. In particular, Super:32's root boost to a shortlist of first actions is not a substitute for PlanAgent's scoring of a complete turn. No gameplay changes were accepted from this comparison; it is evidence to prioritize deeper matched evaluation and search integration, not to tune the root boost by guesswork.


### Reproducible paired delayed-suite analysis tool

Added `tools/audit_compare_delayed.py` and `tests/test_audit_compare_delayed.py`. The tool aligns position IDs and seeds, rejects mismatched artifacts, and reports paired outcome counts, exact two-sided paired-binomial p-values, family and horizon summaries, and per-position solved counts. It is analysis tooling only; no game or agent behaviour was changed by this addition.

The tool was exercised against the downloaded PlanDeep and Plan:32 artifacts, yielding the paired counts above. Its three unit tests cover paired counts, exact-test edge cases, family/horizon grouping, and mismatch rejection. CI verification for the tool and this documentation update is pending.


### Candidate-width experiment: paired family detail and branch health (verified 2026-11-30)

A further extraction of the downloaded Plan-wide:32 and Plan:32 delayed artifacts (run 46331574013, artifact 15344832641) confirms the aggregate paired result and highlights where the extra shortlist changed outcomes. Across the 2,112 matched position/seed trials, Plan-wide had 43 wins where Plan:32 lost and Plan:32 had 3 where Plan-wide lost; the 40-trial net is not a general-game result.

| Suite family | Plan-wide:32 wins | Plan:32 wins | Wide-only | Plan-only |
|---|---:|---:|---:|---:|
| Gig-shaping | 34/144 | 34/144 | 1 | 1 |
| Play-around | 72/192 | 63/192 | 9 | 0 |
| Race | 160/192 | 144/192 | 16 | 0 |
| Defence | 132/208 | 124/208 | 8 | 0 |
| Dice | 134/192 | 135/192 | 1 | 2 |
| Sell-to-afford | 188/224 | 187/224 | 1 | 0 |
| Legend-call | 97/176 | 97/176 | 0 | 0 |

The additional candidates mainly improve this selected suite's race, play-around, and defence cases; they do not add any 16/16 fully solved positions (62 vs 62), and the matched frozen-panel result remains inconclusive at 49.2%. The variant remains an experimental option rather than the default. The larger shortlist costs roughly 36% more time on the measured frozen-panel workload.

Test workflow **46366583527** on commit `62028e19a2df997237f57035c38333fe31a3cd7d` passed pytest, golden-game reproducibility, and the 40-game whole-pool fuzz/invariant test.



## Audit closure: Super:128 completed and promotion decision (2026-11-30)

The isolated Super:128 workflow **46366583523** (commit `62028e19a2df997237f57035c38333fe31a3cd7d`) completed all stages successfully and uploaded artifact `ai-audit-super128` (ID `15358601759`). The JSON files were downloaded and inspected.

- Frozen panel: Super:128 beat the frozen heuristic **315/360 (87.5%)** and the random legal-play policy **353/360 (98.1%)**. The random comparison is near ceiling and not discriminating.
- Matched general-panel comparison: Super:128 vs ISMCTS:128 **191/360 (53.1%)**, with **21 vs 10** wins among 31 discordant paired seeds. The two-sided paired exact test is **p=0.071**; the Wilson interval for the overall game rate is approximately 47.9–58.2%. This does not establish superiority.
- Delayed suite: Super:128 won **708/2,112 (33.5%)** and fully solved **34/132** positions. Horizon 1: **540/1,744 (31.0%)**; horizon 2: **168/368 (45.7%)**. Its weakest large families remain play-around (**18/192, 9.4%**), dice (**44/192, 22.9%**), race (**58/192, 30.2%**), and defend (**53/208, 25.5%**); it also struggled with gig-shaping (**23/144, 16.0%**).
- Paired Super:128 vs Super:32 delayed results: both won 594 trials, Super:128-only 114, Super:32-only 57, neither 1,347. At the position level, Super:128 had more wins on 17 positions, Super:32 on 9, and 106 tied (two-sided exact sign test **p=0.169**). Raising the iteration budget helps the raw trial total but has not demonstrated a position-level improvement.
- Paired Super:128 vs Plan:32 delayed results: both won 637 trials, Super:128-only 71, Plan:32-only **666**, neither 738. At the position level, Super:128 had more wins on 13 positions, Plan:32 on **67**, and 52 tied (two-sided exact sign test **p=6.4e-10**). The selected suite strongly favors whole-turn plan search over root-guided MCTS, while remaining a targeted diagnostic rather than a general win-rate.

### Final interpretation and decision

The audit did not find evidence to promote a gameplay agent or alter game rules:

- The frozen-panel random anomaly is explained by the original random agent's action-seeking bias; the same-panel uniform-legal control scored 355/360 (98.6%), versus 337/360 (93.6%) for the biased random agent. The diagnostic does not indicate a scoring or seat-mirroring defect.
- Plan-wide:32 remains a **registered experimental variant**. Its 16-candidate shortlist gains 40 delayed-suite trials and shows a positive per-position paired result (14 positions favor wide, 2 favor narrow; p=0.0042), but solves the same 62/132 positions, costs about 36% more on the measured panel workload, and the matched panel comparison is inconclusive at 49.2%. This targeted gain does not justify changing the default shortlist.
- PlanDeep was not promoted: the paired delayed suite and matched general panel did not support it.
- Super root guidance was not promoted: Super:128's matched general-panel comparison is inconclusive, and its delayed-suite performance is far below Plan:32. More root-prior tuning without a controlled experiment would be guesswork.

The audit's experimental implementations and analysis tooling are retained on this isolated branch for future testing; the default gameplay agents and game rules remain unchanged. The latest completed test workflow **46380374015** on commit `479b56185541b0bceb51d6e792be8c62c0298131` passed pytest, golden-game reproducibility, and the 40-game whole-pool fuzz/invariant run. This documentation-only closure update does not modify gameplay code. No merge to `main` has been made.
