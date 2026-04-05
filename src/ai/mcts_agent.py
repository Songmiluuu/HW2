from __future__ import annotations

import random
import time

import chess

from src.ai.base_agent import AgentStats, BaseAgent
from src.ai.evaluation import PIECE_VALUES, evaluate_board
from src.ai.mcts_node import MCTSNode
from src.config import DEFAULT_MCTS_EXPLORATION
from src.utils import clamp, evaluation_to_white_reward


class MCTSAgent(BaseAgent):
    def __init__(
        self,
        iterations: int = 500,
        time_budget: float = 1.5,
        limit_mode: str = "iterations",
        exploration_constant: float = DEFAULT_MCTS_EXPLORATION,
        rollout_depth: int = 24,
    ) -> None:
        super().__init__("MCTS")
        self.iterations = iterations
        self.time_budget = time_budget
        self.limit_mode = limit_mode
        self.exploration_constant = exploration_constant
        self.rollout_depth = rollout_depth

    def choose_move(self, board: chess.Board) -> chess.Move | None:
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            self.last_stats = AgentStats(
                algorithm=self.display_name,
                rollout_depth=self.rollout_depth,
            )
            return None

        start_time = time.perf_counter()
        root = MCTSNode(board.copy(stack=False))
        iterations_run = 0

        while self._should_continue(iterations_run, start_time):
            node = root

            while not node.is_terminal and node.is_fully_expanded() and node.children:
                node = node.best_child(self.exploration_constant)

            if not node.is_terminal and node.untried_moves:
                move = self._select_expansion_move(node)
                next_board = node.board.copy(stack=False)
                next_board.push(move)
                node = node.add_child(move, next_board)

            white_score = self._simulate(node.board.copy(stack=False))

            while node is not None:
                node.update(white_score)
                node = node.parent

            iterations_run += 1

        if not root.children:
            best_move = legal_moves[0]
            best_score = 0.5
        else:
            best_child = max(root.children, key=lambda child: (child.visits, child.average_value))
            best_move = best_child.move if best_child.move is not None else legal_moves[0]
            best_score = best_child.average_value

        elapsed = time.perf_counter() - start_time
        self.last_stats = AgentStats(
            algorithm=self.display_name,
            elapsed_time=elapsed,
            iterations=iterations_run,
            rollout_depth=self.rollout_depth,
            score=best_score,
            selected_move=best_move.uci(),
            extra={"limit_mode": self.limit_mode},
        )
        return best_move

    def _should_continue(self, iterations_run: int, start_time: float) -> bool:
        if self.limit_mode == "time":
            if iterations_run == 0:
                return True
            return (time.perf_counter() - start_time) < self.time_budget
        return iterations_run < self.iterations

    def _select_expansion_move(self, node: MCTSNode) -> chess.Move:
        scored_moves = sorted(
            node.untried_moves,
            key=lambda move: self._move_priority(node.board, move),
            reverse=True,
        )
        top_slice = scored_moves[: min(4, len(scored_moves))]
        move = random.choice(top_slice)
        node.untried_moves.remove(move)
        return move

    def _simulate(self, board: chess.Board) -> float:
        depth = 0
        while not board.is_game_over(claim_draw=True) and depth < self.rollout_depth:
            legal_moves = list(board.legal_moves)
            if not legal_moves:
                break
            move = self._select_rollout_move(board, legal_moves)
            board.push(move)
            depth += 1

        if board.is_game_over(claim_draw=True):
            outcome = board.outcome(claim_draw=True)
            if outcome is None or outcome.winner is None:
                return 0.5
            return 1.0 if outcome.winner == chess.WHITE else 0.0

        heuristic_score = evaluate_board(board)
        return clamp(evaluation_to_white_reward(heuristic_score), 0.0, 1.0)

    def _select_rollout_move(self, board: chess.Board, legal_moves: list[chess.Move]) -> chess.Move:
        scored_moves = sorted(
            legal_moves,
            key=lambda move: self._move_priority(board, move),
            reverse=True,
        )
        top_slice = scored_moves[: min(6, len(scored_moves))]
        return random.choice(top_slice)

    def _move_priority(self, board: chess.Board, move: chess.Move) -> int:
        score = 0
        moving_piece = board.piece_at(move.from_square)
        mover_value = PIECE_VALUES.get(moving_piece.piece_type, 0) if moving_piece else 0

        if move.promotion:
            score += 20_000 + PIECE_VALUES.get(move.promotion, 0)
        if board.gives_check(move):
            score += 8_000
        if board.is_capture(move):
            if board.is_en_passant(move):
                captured_value = PIECE_VALUES[chess.PAWN]
            else:
                captured_piece = board.piece_at(move.to_square)
                captured_value = PIECE_VALUES.get(captured_piece.piece_type, 0) if captured_piece else 0
            score += 10_000 + captured_value - mover_value // 10
        if board.is_castling(move):
            score += 300
        return score
