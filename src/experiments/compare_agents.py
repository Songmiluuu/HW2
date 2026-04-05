from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def load_rows(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def _safe_float(row: dict[str, str], key: str) -> float:
    value = row.get(key, "")
    return float(value) if value else 0.0


def summarize_rows(rows: list[dict[str, str]]) -> dict[str, float | int | str]:
    total_games = len(rows)
    alpha_beta_wins = sum(1 for row in rows if row.get("winner_agent") == "Alpha-Beta")
    mcts_wins = sum(1 for row in rows if row.get("winner_agent") == "MCTS")
    draws = total_games - alpha_beta_wins - mcts_wins

    ab_times = [_safe_float(row, "avg_alphabeta_time_s") for row in rows]
    mcts_times = [_safe_float(row, "avg_mcts_time_s") for row in rows]
    ab_nodes = [_safe_float(row, "avg_alphabeta_nodes") for row in rows]
    mcts_iterations = [_safe_float(row, "avg_mcts_iterations") for row in rows]
    move_counts = [_safe_float(row, "plies") for row in rows]

    avg_ab_time = statistics.fmean(ab_times) if ab_times else 0.0
    avg_mcts_time = statistics.fmean(mcts_times) if mcts_times else 0.0
    avg_ab_nodes = statistics.fmean(ab_nodes) if ab_nodes else 0.0
    avg_mcts_iters = statistics.fmean(mcts_iterations) if mcts_iterations else 0.0
    avg_plies = statistics.fmean(move_counts) if move_counts else 0.0

    ab_stability = statistics.pstdev(ab_times) if len(ab_times) > 1 else 0.0
    mcts_stability = statistics.pstdev(mcts_times) if len(mcts_times) > 1 else 0.0

    if alpha_beta_wins > mcts_wins:
        stronger_agent = "Alpha-Beta"
    elif mcts_wins > alpha_beta_wins:
        stronger_agent = "MCTS"
    else:
        stronger_agent = "Tie"

    if avg_ab_time < avg_mcts_time:
        faster_agent = "Alpha-Beta"
    elif avg_mcts_time < avg_ab_time:
        faster_agent = "MCTS"
    else:
        faster_agent = "Tie"

    if ab_stability < mcts_stability:
        more_stable_agent = "Alpha-Beta"
    elif mcts_stability < ab_stability:
        more_stable_agent = "MCTS"
    else:
        more_stable_agent = "Tie"

    return {
        "total_games": total_games,
        "alpha_beta_wins": alpha_beta_wins,
        "mcts_wins": mcts_wins,
        "draws": draws,
        "avg_ab_time": avg_ab_time,
        "avg_mcts_time": avg_mcts_time,
        "avg_ab_nodes": avg_ab_nodes,
        "avg_mcts_iterations": avg_mcts_iters,
        "avg_plies": avg_plies,
        "ab_stability": ab_stability,
        "mcts_stability": mcts_stability,
        "stronger_agent": stronger_agent,
        "faster_agent": faster_agent,
        "more_stable_agent": more_stable_agent,
    }


def build_markdown_summary(summary: dict[str, float | int | str]) -> str:
    return f"""# Benchmark Summary

## Setup

- Games: {summary["total_games"]}
- Matchup: Alpha-Beta vs MCTS
- Fairness: each agent played both White and Black

## Aggregate Results

| Metric | Alpha-Beta | MCTS |
| --- | ---: | ---: |
| Wins | {summary["alpha_beta_wins"]} | {summary["mcts_wins"]} |
| Average move time (s) | {summary["avg_ab_time"]:.4f} | {summary["avg_mcts_time"]:.4f} |
| Average nodes / iterations | {summary["avg_ab_nodes"]:.1f} nodes | {summary["avg_mcts_iterations"]:.1f} iterations |
| Move-time standard deviation | {summary["ab_stability"]:.4f} | {summary["mcts_stability"]:.4f} |

Draws: {summary["draws"]}

Average game length: {summary["avg_plies"]:.1f} plies

## Automatic Remarks

- Stronger agent in this benchmark: {summary["stronger_agent"]}
- Faster agent in this benchmark: {summary["faster_agent"]}
- More stable agent by move-time variance: {summary["more_stable_agent"]}

## Interpretation

- Alpha-Beta uses deterministic search with pruning, so its node count is the key cost indicator.
- MCTS trades exact minimax depth for repeated sampling, so iteration count is its key cost indicator.
- Use this summary together with the per-game CSV for the report section in `docs/comparison.md`.
"""


def write_summary(csv_path: Path, output_path: Path) -> Path:
    rows = load_rows(csv_path)
    summary = summarize_rows(rows)
    markdown = build_markdown_summary(summary)
    output_path.write_text(markdown, encoding="utf-8")
    return output_path


def main() -> None:
    csv_path = PROJECT_ROOT / "results" / "benchmark_results.csv"
    output_path = PROJECT_ROOT / "results" / "benchmark_summary.md"
    write_summary(csv_path, output_path)
    print(f"Summary written to {output_path}")


if __name__ == "__main__":
    main()
