# Benchmark Summary

## Setup

- Games: 10
- Matchup: Alpha-Beta vs MCTS
- Fairness: each agent played both White and Black

## Aggregate Results

| Metric | Alpha-Beta | MCTS |
| --- | ---: | ---: |
| Wins | 10 | 0 |
| Average move time (s) | 0.5980 | 0.2537 |
| Average nodes / iterations | 1835.1 nodes | 38.4 iterations |
| Move-time standard deviation | 0.1520 | 0.0009 |

Draws: 0

Average game length: 40.7 plies

## Automatic Remarks

- Stronger agent in this benchmark: Alpha-Beta
- Faster agent in this benchmark: MCTS
- More stable agent by move-time variance: MCTS

## Interpretation

- Alpha-Beta uses deterministic search with pruning, so its node count is the key cost indicator.
- MCTS trades exact minimax depth for repeated sampling, so iteration count is its key cost indicator.
- Use this summary together with the per-game CSV for the report section in `docs/comparison.md`.
