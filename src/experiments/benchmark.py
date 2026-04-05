from __future__ import annotations

import csv
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import chess


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.alpha_beta_agent import AlphaBetaAgent
from src.ai.mcts_agent import MCTSAgent
from src.experiments.compare_agents import write_summary


@dataclass(frozen=True)
class BenchmarkSettings:
    games_per_side: int = 5
    alpha_beta_depth: int = 3
    mcts_iterations: int = 100
    mcts_time_limit: float = 0.25
    mcts_limit_mode: str = "time"
    mcts_rollout_depth: int = 12
    max_plies: int = 60


def _create_agent(agent_name: str, settings: BenchmarkSettings):
    if agent_name == "Alpha-Beta":
        return AlphaBetaAgent(max_depth=settings.alpha_beta_depth)
    if agent_name == "MCTS":
        return MCTSAgent(
            iterations=settings.mcts_iterations,
            time_budget=settings.mcts_time_limit,
            limit_mode=settings.mcts_limit_mode,
            rollout_depth=settings.mcts_rollout_depth,
        )
    raise ValueError(f"Unsupported agent: {agent_name}")


def _winner_agent_label(outcome: chess.Outcome | None, white_agent: str, black_agent: str) -> str:
    if outcome is None or outcome.winner is None:
        return "Draw"
    return white_agent if outcome.winner == chess.WHITE else black_agent


def play_single_game(game_id: int, white_agent_name: str, black_agent_name: str, settings: BenchmarkSettings) -> dict[str, object]:
    random.seed(2026 + game_id)
    board = chess.Board()
    white_agent = _create_agent(white_agent_name, settings)
    black_agent = _create_agent(black_agent_name, settings)

    timings = {chess.WHITE: [], chess.BLACK: []}
    alpha_beta_times: list[float] = []
    mcts_times: list[float] = []
    alpha_beta_nodes: list[int] = []
    mcts_iterations: list[int] = []

    game_start = time.perf_counter()
    plies = 0

    while not board.is_game_over(claim_draw=True) and plies < settings.max_plies:
        agent = white_agent if board.turn == chess.WHITE else black_agent
        move = agent.choose_move(board)
        legal_moves = list(board.legal_moves)
        if move is None or move not in board.legal_moves:
            move = legal_moves[0]

        stats = agent.get_last_stats()
        timings[board.turn].append(stats.elapsed_time)
        if agent.display_name == "Alpha-Beta":
            alpha_beta_times.append(stats.elapsed_time)
            alpha_beta_nodes.append(stats.nodes_searched)
        else:
            mcts_times.append(stats.elapsed_time)
            mcts_iterations.append(stats.iterations)

        board.push(move)
        plies += 1

    elapsed = time.perf_counter() - game_start
    outcome = board.outcome(claim_draw=True) if board.is_game_over(claim_draw=True) else None

    if plies >= settings.max_plies and outcome is None:
        winner = "Draw"
        result = "1/2-1/2"
        winner_agent = "Draw"
    else:
        winner = "White" if outcome and outcome.winner == chess.WHITE else "Black" if outcome and outcome.winner == chess.BLACK else "Draw"
        result = outcome.result() if outcome is not None else "1/2-1/2"
        winner_agent = _winner_agent_label(outcome, white_agent_name, black_agent_name)

    return {
        "game_id": game_id,
        "white_agent": white_agent_name,
        "black_agent": black_agent_name,
        "winner": winner,
        "winner_agent": winner_agent,
        "result": result,
        "plies": plies,
        "avg_white_time_s": round(sum(timings[chess.WHITE]) / max(1, len(timings[chess.WHITE])), 4),
        "avg_black_time_s": round(sum(timings[chess.BLACK]) / max(1, len(timings[chess.BLACK])), 4),
        "avg_alphabeta_time_s": round(sum(alpha_beta_times) / max(1, len(alpha_beta_times)), 4),
        "avg_mcts_time_s": round(sum(mcts_times) / max(1, len(mcts_times)), 4),
        "avg_alphabeta_nodes": round(sum(alpha_beta_nodes) / max(1, len(alpha_beta_nodes)), 1),
        "avg_mcts_iterations": round(sum(mcts_iterations) / max(1, len(mcts_iterations)), 1),
        "total_game_time_s": round(elapsed, 4),
    }


def run_benchmark(settings: BenchmarkSettings) -> tuple[Path, Path]:
    results_dir = PROJECT_ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    csv_path = results_dir / "benchmark_results.csv"
    summary_path = results_dir / "benchmark_summary.md"

    rows: list[dict[str, object]] = []
    game_id = 1
    for _ in range(settings.games_per_side):
        rows.append(play_single_game(game_id, "Alpha-Beta", "MCTS", settings))
        game_id += 1
    for _ in range(settings.games_per_side):
        rows.append(play_single_game(game_id, "MCTS", "Alpha-Beta", settings))
        game_id += 1

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        fieldnames = [
            "game_id",
            "white_agent",
            "black_agent",
            "winner",
            "winner_agent",
            "result",
            "plies",
            "avg_white_time_s",
            "avg_black_time_s",
            "avg_alphabeta_time_s",
            "avg_mcts_time_s",
            "avg_alphabeta_nodes",
            "avg_mcts_iterations",
            "total_game_time_s",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    write_summary(csv_path, summary_path)
    return csv_path, summary_path


def main() -> None:
    settings = BenchmarkSettings()
    csv_path, summary_path = run_benchmark(settings)
    print(f"Benchmark CSV written to {csv_path}")
    print(f"Benchmark summary written to {summary_path}")


if __name__ == "__main__":
    main()
