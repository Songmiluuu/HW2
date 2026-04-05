from __future__ import annotations

import threading

import chess

from src.ai.alpha_beta_agent import AlphaBetaAgent
from src.ai.base_agent import AgentStats, BaseAgent
from src.ai.mcts_agent import MCTSAgent
from src.config import MatchConfig
from src.utils import format_player_label, format_status_text


class GameManager:
    def __init__(self, match_config: MatchConfig) -> None:
        self.config = match_config
        self._lock = threading.Lock()
        self._job_token = 0
        self._pending_result: dict[str, object] | None = None
        self.ai_thread: threading.Thread | None = None
        self.ai_thinking = False
        self.thinking_color: chess.Color | None = None
        self.reset()

    def reset(self) -> None:
        self._job_token += 1
        self.board = chess.Board()
        self.selected_square: chess.Square | None = None
        self.legal_moves_for_selection: list[chess.Move] = []
        self.last_move: chess.Move | None = None
        self.move_history: list[str] = []
        self.status_text = format_status_text(self.board)
        self.white_agent = self._create_agent(self.config.white_player)
        self.black_agent = self._create_agent(self.config.black_player)
        self.agent_stats: dict[chess.Color, AgentStats | None] = {
            chess.WHITE: None,
            chess.BLACK: None,
        }
        self.ai_thinking = False
        self.thinking_color = None
        self.ai_thread = None
        with self._lock:
            self._pending_result = None

    def shutdown(self) -> None:
        self._job_token += 1
        self.ai_thinking = False
        self.thinking_color = None
        with self._lock:
            self._pending_result = None

    @property
    def is_game_over(self) -> bool:
        return self.board.is_game_over(claim_draw=True)

    def _create_agent(self, player_type: str) -> BaseAgent | None:
        if player_type == "human":
            return None
        if player_type == "alphabeta":
            return AlphaBetaAgent(max_depth=self.config.alpha_beta_depth)
        if player_type == "mcts":
            return MCTSAgent(
                iterations=self.config.mcts_iterations,
                time_budget=self.config.mcts_time_limit,
                limit_mode=self.config.mcts_limit_mode,
                rollout_depth=self.config.mcts_rollout_depth,
            )
        raise ValueError(f"Unsupported player type: {player_type}")

    def player_type_for_color(self, color: chess.Color) -> str:
        return self.config.white_player if color == chess.WHITE else self.config.black_player

    def display_name_for_color(self, color: chess.Color) -> str:
        return format_player_label(self.player_type_for_color(color))

    def agent_for_color(self, color: chess.Color) -> BaseAgent | None:
        return self.white_agent if color == chess.WHITE else self.black_agent

    def current_turn_is_human(self) -> bool:
        return self.player_type_for_color(self.board.turn) == "human"

    def clear_selection(self) -> None:
        self.selected_square = None
        self.legal_moves_for_selection = []

    def select_square(self, square: chess.Square) -> None:
        self.selected_square = square
        self.legal_moves_for_selection = [
            move for move in self.board.legal_moves if move.from_square == square
        ]

    def handle_human_square(self, square: chess.Square) -> None:
        if self.is_game_over or self.ai_thinking or not self.current_turn_is_human():
            return

        piece = self.board.piece_at(square)
        current_color = self.board.turn

        if self.selected_square is None:
            if piece is not None and piece.color == current_color:
                self.select_square(square)
            return

        if square == self.selected_square:
            self.clear_selection()
            return

        move = self._matching_move(self.selected_square, square)
        if move is not None:
            self.apply_move(move)
            return

        if piece is not None and piece.color == current_color:
            self.select_square(square)
            return

        self.clear_selection()

    def _matching_move(self, from_square: chess.Square, to_square: chess.Square) -> chess.Move | None:
        candidate_moves = [
            move
            for move in self.board.legal_moves
            if move.from_square == from_square and move.to_square == to_square
        ]
        if not candidate_moves:
            return None

        queen_promotions = [move for move in candidate_moves if move.promotion == chess.QUEEN]
        if queen_promotions:
            return queen_promotions[0]
        return candidate_moves[0]

    def apply_move(self, move: chess.Move) -> None:
        san_move = self.board.san(move)
        self.board.push(move)
        self.last_move = move
        self.move_history.append(san_move)
        self.clear_selection()
        self.status_text = format_status_text(self.board)

    def update(self) -> None:
        self._collect_ai_result()
        if self.is_game_over or self.ai_thinking or self.current_turn_is_human():
            self.status_text = format_status_text(self.board)
            return
        self._start_ai_search()

    def _start_ai_search(self) -> None:
        color_to_move = self.board.turn
        agent = self.agent_for_color(color_to_move)
        if agent is None:
            return

        board_copy = self.board.copy(stack=False)
        self.ai_thinking = True
        self.thinking_color = color_to_move
        self.status_text = (
            f"Thinking... {self.display_name_for_color(color_to_move)} for "
            f"{'White' if color_to_move == chess.WHITE else 'Black'}."
        )
        self._job_token += 1
        token = self._job_token

        def worker() -> None:
            move = agent.choose_move(board_copy)
            stats = agent.get_last_stats()
            with self._lock:
                self._pending_result = {
                    "token": token,
                    "color": color_to_move,
                    "move": move,
                    "stats": stats,
                }

        self.ai_thread = threading.Thread(target=worker, daemon=True)
        self.ai_thread.start()

    def _collect_ai_result(self) -> None:
        with self._lock:
            result = self._pending_result
            self._pending_result = None

        if result is None:
            return
        if result["token"] != self._job_token:
            return

        self.ai_thinking = False
        self.thinking_color = None
        self.ai_thread = None

        color = result["color"]
        move = result["move"]
        stats = result["stats"]
        if isinstance(stats, AgentStats):
            self.agent_stats[color] = stats

        if not isinstance(move, chess.Move) or move not in self.board.legal_moves:
            legal_moves = list(self.board.legal_moves)
            if not legal_moves:
                self.status_text = format_status_text(self.board)
                return
            move = legal_moves[0]

        self.apply_move(move)
