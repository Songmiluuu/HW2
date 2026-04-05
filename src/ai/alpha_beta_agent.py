from __future__ import annotations

import math
import time

import chess

from src.ai.base_agent import AgentStats, BaseAgent
from src.ai.evaluation import PIECE_VALUES, evaluate_board


class AlphaBetaAgent(BaseAgent):
    def __init__(self, max_depth: int = 3) -> None:
        super().__init__("Alpha-Beta")
        self.max_depth = max_depth
        self.nodes_searched = 0

    def choose_move(self, board: chess.Board) -> chess.Move | None:
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            self.last_stats = AgentStats(
                algorithm=self.display_name,
                depth=self.max_depth,
            )
            return None

        start_time = time.perf_counter()
        self.nodes_searched = 0
        maximizing = board.turn == chess.WHITE
        alpha = -math.inf
        beta = math.inf
        best_score = -math.inf if maximizing else math.inf
        best_move = legal_moves[0]

        ordered_moves = self.order_moves(board, legal_moves)
        for move in ordered_moves:
            board.push(move)
            score = self._search(board, self.max_depth - 1, alpha, beta)
            board.pop()

            if maximizing and score > best_score:
                best_score = score
                best_move = move
                alpha = max(alpha, best_score)
            elif not maximizing and score < best_score:
                best_score = score
                best_move = move
                beta = min(beta, best_score)

        elapsed = time.perf_counter() - start_time
        self.last_stats = AgentStats(
            algorithm=self.display_name,
            elapsed_time=elapsed,
            nodes_searched=self.nodes_searched,
            depth=self.max_depth,
            score=best_score / 100.0,
            selected_move=best_move.uci(),
        )
        return best_move

    def _search(self, board: chess.Board, depth: int, alpha: float, beta: float) -> float:
        self.nodes_searched += 1
        if depth == 0 or board.is_game_over(claim_draw=True):
            return float(evaluate_board(board))

        ordered_moves = self.order_moves(board, list(board.legal_moves))
        if board.turn == chess.WHITE:
            value = -math.inf
            for move in ordered_moves:
                board.push(move)
                value = max(value, self._search(board, depth - 1, alpha, beta))
                board.pop()
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value

        value = math.inf
        for move in ordered_moves:
            board.push(move)
            value = min(value, self._search(board, depth - 1, alpha, beta))
            board.pop()
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value

    def order_moves(self, board: chess.Board, moves: list[chess.Move]) -> list[chess.Move]:
        def move_priority(move: chess.Move) -> int:
            score = 0
            moving_piece = board.piece_at(move.from_square)
            mover_value = PIECE_VALUES.get(moving_piece.piece_type, 0) if moving_piece else 0

            if move.promotion:
                score += 20_000 + PIECE_VALUES.get(move.promotion, 0)
            if board.gives_check(move):
                score += 9_000
            if board.is_capture(move):
                if board.is_en_passant(move):
                    captured_value = PIECE_VALUES[chess.PAWN]
                else:
                    captured_piece = board.piece_at(move.to_square)
                    captured_value = PIECE_VALUES.get(captured_piece.piece_type, 0) if captured_piece else 0
                score += 10_000 + captured_value - mover_value // 10
            if board.is_castling(move):
                score += 500
            return score

        return sorted(moves, key=move_priority, reverse=True)
