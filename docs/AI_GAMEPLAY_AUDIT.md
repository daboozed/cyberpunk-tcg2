# AI Gameplay Audit Plan

This document defines a reproducible, source-grounded audit of the simulator's agents. It is a plan, not a report of completed testing.

## Scope
- Trace agent decision pipelines from legal options to selected action.
- Review agent implementations and their opponent-response assumptions.
- Measure behavior using logs/replays and paired, seat-mirrored benchmarks.
- Separate source-confirmed observations, reproduced test results, repository documentation, and hypotheses.

## Gameplay metrics
- Unit deployment and unit interaction
- Attacks, target selection, outcomes, blocks, and blockers consumed
- Gig contest, ownership changes, and victory-condition progress
- Eddies earned, sold cards, resources spent and left
- Gear/Program use and Legend activations
- Game length and outcome

## Reproducibility
Record commit SHA, agent versions, decklists, seeds, game count, seat-mirroring procedure, and exact command for each benchmark. Preserve replay files for representative games.

## Audit stages
1. Source inventory and decision-flow tracing.
2. Behavior metric and log/replay review.
3. Paired benchmark design and reproduction of documented results.
4. Findings, prioritized improvements, and proposed Super AI architecture.

No gameplay or training results are considered verified until the tests or benchmark are run and recorded.
