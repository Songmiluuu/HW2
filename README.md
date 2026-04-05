# Chess AI Project

Chess AI with GUI written in Python for Homework 2 of *Introduction to Artificial Intelligence*.

The project focuses on rubric coverage and demo stability rather than engine strength. It includes:

- Playable chess GUI with `pygame`
- Full chess rules via `python-chess`
- Alpha-Beta Pruning agent
- Monte Carlo Tree Search agent
- Benchmark scripts and result export
- Documentation that can be reused in the report

## Rubric Coverage

- `Chess GUI chạy được`: `main.py`, `src/game_manager.py`, `src/renderer.py`
- `AI dùng Alpha-Beta Pruning`: `src/ai/alpha_beta_agent.py`
- `AI dùng Monte Carlo Tree Search (MCTS)`: `src/ai/mcts_agent.py`, `src/ai/mcts_node.py`
- `So sánh Alpha-Beta vs MCTS + documentation`: `src/experiments/benchmark.py`, `src/experiments/compare_agents.py`, `results/`, `docs/`

## Requirements

- Python 3.11+
- `pygame`
- `python-chess`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run The GUI

From the project root:

```bash
python main.py
```

Available modes:

- Human vs Human
- Human vs AlphaBeta
- Human vs MCTS
- AlphaBeta vs MCTS

Menu settings:

- Alpha-Beta depth
- MCTS iterations
- MCTS time budget
- MCTS rollout depth
- Human side selection for Human vs AI modes

In-game controls:

- `Restart`
- `Back to Menu`
- `Esc`: return to menu
- `R`: restart match

Notes:

- Promotion for human moves defaults to queen if multiple promotion choices exist.
- Castling, en passant, check, checkmate, stalemate, and draw detection are handled by `python-chess`.

## Run The Benchmark

Generate benchmark CSV and Markdown summary:

```bash
python -m src.experiments.benchmark
```

Generated files:

- `results/benchmark_results.csv`
- `results/benchmark_summary.md`

The default benchmark runs 10 games total:

- 5 games with Alpha-Beta as White
- 5 games with MCTS as White

Default benchmark settings:

- Alpha-Beta depth = 3
- MCTS = time budget 0.25 seconds per move
- Rollout depth = 12
- Max plies per game = 60

Reason:

- the benchmark is intended to finish reliably on typical student laptops while still producing fair, reproducible data
- the GUI still supports both MCTS iteration mode and time-budget mode

Latest recorded summary:

- Alpha-Beta wins: 10
- MCTS wins: 0
- Average Alpha-Beta move time: 0.5980s
- Average MCTS move time: 0.2537s
- Average Alpha-Beta nodes: 1835.1
- Average MCTS iterations under 0.25s budget: 38.4

## Screenshots

Menu:

![Menu Screenshot](docs/screenshots/menu.png)

Gameplay:

![Gameplay Screenshot](docs/screenshots/gameplay.png)

## Project Structure

```text
chess_ai_project/
├── main.py
├── requirements.txt
├── README.md
├── assets/
│   └── pieces/
├── src/
│   ├── config.py
│   ├── game_manager.py
│   ├── renderer.py
│   ├── input_handler.py
│   ├── utils.py
│   ├── ai/
│   ├── ui/
│   └── experiments/
├── docs/
│   ├── architecture.md
│   ├── alpha_beta.md
│   ├── mcts.md
│   ├── comparison.md
│   └── screenshots/
└── results/
```

## Main Files

- `main.py`: application entry point and scene switching
- `src/game_manager.py`: board state, move application, turn control, AI scheduling
- `src/renderer.py`: chessboard, pieces, highlights, info panel, endgame overlay
- `src/input_handler.py`: mouse click to square mapping and human move dispatch
- `src/ai/alpha_beta_agent.py`: minimax with alpha-beta pruning and move ordering
- `src/ai/mcts_agent.py`: MCTS loop with selection, expansion, simulation, backpropagation
- `src/ai/evaluation.py`: material, mobility, check, and terminal evaluation
- `src/experiments/benchmark.py`: automated Alpha-Beta vs MCTS matches
- `src/experiments/compare_agents.py`: CSV aggregation and Markdown summary generation

## Quick Demo In 1 Minute

1. Run `python main.py`
2. Click `Human vs AlphaBeta`
3. Keep Alpha-Beta depth at `3`
4. Play `e4`, `Nf3`, `Bc4` to show legal move highlighting and AI response
5. Click `Back to Menu`
6. Start `AlphaBeta vs MCTS` to show AI vs AI mode and live stats panel
7. Mention that benchmark output is exported to `results/benchmark_results.csv` and `results/benchmark_summary.md`

## Documentation

- `docs/architecture.md`
- `docs/alpha_beta.md`
- `docs/mcts.md`
- `docs/comparison.md`

These files are written in report-friendly form so they can be reused directly in the homework writeup.
