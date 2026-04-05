# Alpha-Beta vs MCTS

## Objective

The purpose of the comparison is to evaluate two different AI strategies for chess under controlled settings:

- Alpha-Beta Pruning
- Monte Carlo Tree Search

The comparison is not meant to find a grandmaster-level engine. The goal is to show measurable differences in search style, speed, and match outcome.

## Experimental Setup

Benchmark script:

- `src/experiments/benchmark.py`

Summary script:

- `src/experiments/compare_agents.py`

Default configuration:

- 10 games total
- 5 games with Alpha-Beta as White
- 5 games with MCTS as White
- Alpha-Beta depth = 3
- MCTS time budget = 0.25 seconds per move
- MCTS rollout depth = 12
- Maximum 60 plies per game

This configuration was chosen so the full 10-game benchmark can complete reliably on typical student hardware while still keeping both agents constrained by explicit search budgets.

## Recorded Metrics

For each game, the benchmark writes:

- winner
- winner agent
- result string
- number of plies
- average move time for White
- average move time for Black
- average Alpha-Beta move time
- average MCTS move time
- average Alpha-Beta nodes searched
- average MCTS iterations
- total game time

## Output Files

- `results/benchmark_results.csv`
- `results/benchmark_summary.md`

## Latest Benchmark Result

The benchmark was executed with the default configuration above and produced the following aggregate result:

| Metric | Alpha-Beta | MCTS |
| --- | ---: | ---: |
| Wins | 10 | 0 |
| Average move time (s) | 0.5980 | 0.2537 |
| Average nodes / iterations | 1835.1 nodes | 38.4 iterations |
| Move-time standard deviation | 0.1520 | 0.0009 |

Additional observations:

- Draws: 0
- Average game length: 40.7 plies
- Stronger agent in this benchmark: Alpha-Beta
- Faster agent in this benchmark: MCTS
- More stable agent by move-time variance: MCTS

## How To Read The Comparison

### Stronger Agent

The stronger agent is the one with more wins across the 10 benchmark games.

### Faster Agent

The faster agent is the one with lower average move time.

### More Stable Agent

This project measures stability using the standard deviation of per-game move time:

- lower variance means more stable compute cost

## Expected Interpretation Pattern

In general:

- Alpha-Beta tends to be more deterministic and easier to interpret
- MCTS tends to be more flexible but noisier because of stochastic rollouts
- Alpha-Beta performance depends heavily on the heuristic evaluation
- MCTS performance depends heavily on rollout budget and rollout quality

## Report Writing Tip

Use this document together with:

- `docs/alpha_beta.md`
- `docs/mcts.md`
- `results/benchmark_summary.md`

The benchmark summary file contains the latest aggregated numbers and short automatic remarks for:

- stronger agent
- faster agent
- more stable agent

After running the benchmark, copy the result table and conclusions from `results/benchmark_summary.md` into the final report.
