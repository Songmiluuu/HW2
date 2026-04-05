from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

import chess

from src.config import (
    BOARD_ORIGIN_X,
    BOARD_ORIGIN_Y,
    BOARD_SIZE,
    PLAYER_LABELS,
    SQUARE_SIZE,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "assets" / "pieces"
DOCS_SCREENSHOTS_DIR = PROJECT_ROOT / "docs" / "screenshots"
RESULTS_DIR = PROJECT_ROOT / "results"

PIECE_ASSET_NAMES = {
    "P": "wp.png",
    "N": "wn.png",
    "B": "wb.png",
    "R": "wr.png",
    "Q": "wq.png",
    "K": "wk.png",
    "p": "bp.png",
    "n": "bn.png",
    "b": "bb.png",
    "r": "br.png",
    "q": "bq.png",
    "k": "bk.png",
}

UNICODE_PIECE_GLYPHS = {
    "P": "♙",
    "N": "♘",
    "B": "♗",
    "R": "♖",
    "Q": "♕",
    "K": "♔",
    "p": "♟",
    "n": "♞",
    "b": "♝",
    "r": "♜",
    "q": "♛",
    "k": "♚",
}

PREFERRED_PIECE_FONTS = [
    "Segoe UI Symbol",
    "DejaVu Sans",
    "Arial Unicode MS",
    "Cambria Math",
]

PIECE_FONT_PATH_CANDIDATES = [
    Path("C:/Windows/Fonts/seguisym.ttf"),
    Path("C:/Windows/Fonts/DejaVuSans.ttf"),
]


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def square_to_screen(square: chess.Square) -> tuple[int, int]:
    file_index = chess.square_file(square)
    rank_index = 7 - chess.square_rank(square)
    return (
        BOARD_ORIGIN_X + file_index * SQUARE_SIZE,
        BOARD_ORIGIN_Y + rank_index * SQUARE_SIZE,
    )


def mouse_to_square(mouse_pos: tuple[int, int]) -> chess.Square | None:
    x_pos, y_pos = mouse_pos
    if not (
        BOARD_ORIGIN_X <= x_pos < BOARD_ORIGIN_X + BOARD_SIZE
        and BOARD_ORIGIN_Y <= y_pos < BOARD_ORIGIN_Y + BOARD_SIZE
    ):
        return None

    file_index = (x_pos - BOARD_ORIGIN_X) // SQUARE_SIZE
    rank_index = 7 - ((y_pos - BOARD_ORIGIN_Y) // SQUARE_SIZE)
    return chess.square(file_index, rank_index)


def format_player_label(player_type: str) -> str:
    return PLAYER_LABELS.get(player_type, player_type.title())


def format_status_text(board: chess.Board) -> str:
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"Checkmate. {winner} wins."
    if board.is_stalemate():
        return "Draw by stalemate."
    if board.is_insufficient_material():
        return "Draw by insufficient material."
    if board.can_claim_threefold_repetition():
        return "Threefold repetition can be claimed."
    if board.can_claim_fifty_moves():
        return "Fifty-move rule can be claimed."
    if board.is_check():
        side = "White" if board.turn == chess.WHITE else "Black"
        return f"{side} to move and is in check."
    side = "White" if board.turn == chess.WHITE else "Black"
    return f"{side} to move."


def outcome_to_winner(outcome: chess.Outcome | None) -> str:
    if outcome is None or outcome.winner is None:
        return "Draw"
    return "White" if outcome.winner == chess.WHITE else "Black"


def outcome_to_result(outcome: chess.Outcome | None) -> str:
    if outcome is None:
        return "1/2-1/2"
    return outcome.result()


def chunk_move_history(moves: Iterable[str]) -> list[str]:
    move_list = list(moves)
    lines: list[str] = []
    for index in range(0, len(move_list), 2):
        move_number = index // 2 + 1
        white_move = move_list[index]
        black_move = move_list[index + 1] if index + 1 < len(move_list) else ""
        lines.append(f"{move_number}. {white_move} {black_move}".rstrip())
    return lines


def evaluation_to_white_reward(score: float) -> float:
    return 0.5 + math.tanh(score / 1800.0) * 0.5
