from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


PlayerType = Literal["human", "alphabeta", "mcts"]
MCTSLimitMode = Literal["iterations", "time"]

FPS = 60

BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
BOARD_ORIGIN_X = 24
BOARD_ORIGIN_Y = 40

PANEL_WIDTH = 300
PANEL_ORIGIN_X = BOARD_ORIGIN_X + BOARD_SIZE + 24
PANEL_ORIGIN_Y = 20

WINDOW_WIDTH = PANEL_ORIGIN_X + PANEL_WIDTH + 24
WINDOW_HEIGHT = 720

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
BACKGROUND_COLOR = (18, 22, 28)
PANEL_BACKGROUND = (28, 34, 42)
PANEL_SECTION = (40, 48, 58)
TEXT_PRIMARY = (241, 243, 245)
TEXT_MUTED = (189, 197, 205)
ACCENT = (66, 153, 225)
ACCENT_HOVER = (49, 130, 206)
SUCCESS = (104, 211, 145)
WARNING = (246, 173, 85)
DANGER = (245, 101, 101)
HIGHLIGHT_LAST_MOVE = (250, 214, 54, 110)
HIGHLIGHT_SELECTED = (66, 153, 225, 120)
HIGHLIGHT_TARGET = (72, 187, 120, 175)
HIGHLIGHT_CAPTURE = (245, 101, 101, 185)
OVERLAY = (8, 10, 14, 180)

DEFAULT_ALPHA_BETA_DEPTH = 3
DEFAULT_MCTS_ITERATIONS = 500
DEFAULT_MCTS_TIME_LIMIT = 1.5
DEFAULT_MCTS_ROLLOUT_DEPTH = 24
DEFAULT_MCTS_EXPLORATION = 1.41

MIN_ALPHA_BETA_DEPTH = 1
MAX_ALPHA_BETA_DEPTH = 5
MIN_MCTS_ITERATIONS = 100
MAX_MCTS_ITERATIONS = 3000
MCTS_ITERATION_STEP = 100
MIN_MCTS_TIME_LIMIT = 0.5
MAX_MCTS_TIME_LIMIT = 5.0
MCTS_TIME_STEP = 0.5
MIN_MCTS_ROLLOUT_DEPTH = 8
MAX_MCTS_ROLLOUT_DEPTH = 48
MCTS_ROLLOUT_STEP = 4

MODE_BUTTONS: list[tuple[str, str]] = [
    ("human_vs_human", "Human vs Human"),
    ("human_vs_alphabeta", "Human vs AlphaBeta"),
    ("human_vs_mcts", "Human vs MCTS"),
    ("alphabeta_vs_mcts", "AlphaBeta vs MCTS"),
]

PLAYER_LABELS: dict[PlayerType, str] = {
    "human": "Human",
    "alphabeta": "Alpha-Beta",
    "mcts": "MCTS",
}


@dataclass(frozen=True)
class MatchConfig:
    mode_key: str
    mode_label: str
    white_player: PlayerType
    black_player: PlayerType
    human_side: str = "white"
    alpha_beta_depth: int = DEFAULT_ALPHA_BETA_DEPTH
    mcts_limit_mode: MCTSLimitMode = "iterations"
    mcts_iterations: int = DEFAULT_MCTS_ITERATIONS
    mcts_time_limit: float = DEFAULT_MCTS_TIME_LIMIT
    mcts_rollout_depth: int = DEFAULT_MCTS_ROLLOUT_DEPTH
    mcts_exploration_constant: float = DEFAULT_MCTS_EXPLORATION


def create_match_config(
    mode_key: str,
    human_side: str = "white",
    alpha_beta_depth: int = DEFAULT_ALPHA_BETA_DEPTH,
    mcts_limit_mode: MCTSLimitMode = "iterations",
    mcts_iterations: int = DEFAULT_MCTS_ITERATIONS,
    mcts_time_limit: float = DEFAULT_MCTS_TIME_LIMIT,
    mcts_rollout_depth: int = DEFAULT_MCTS_ROLLOUT_DEPTH,
) -> MatchConfig:
    label_lookup = dict(MODE_BUTTONS)
    if mode_key not in label_lookup:
        raise ValueError(f"Unsupported mode: {mode_key}")

    if mode_key == "human_vs_human":
        white_player: PlayerType = "human"
        black_player: PlayerType = "human"
    elif mode_key == "human_vs_alphabeta":
        white_player = "human" if human_side == "white" else "alphabeta"
        black_player = "alphabeta" if human_side == "white" else "human"
    elif mode_key == "human_vs_mcts":
        white_player = "human" if human_side == "white" else "mcts"
        black_player = "mcts" if human_side == "white" else "human"
    elif mode_key == "alphabeta_vs_mcts":
        white_player = "alphabeta"
        black_player = "mcts"
    else:
        raise ValueError(f"Unsupported mode: {mode_key}")

    return MatchConfig(
        mode_key=mode_key,
        mode_label=label_lookup[mode_key],
        white_player=white_player,
        black_player=black_player,
        human_side=human_side,
        alpha_beta_depth=alpha_beta_depth,
        mcts_limit_mode=mcts_limit_mode,
        mcts_iterations=mcts_iterations,
        mcts_time_limit=mcts_time_limit,
        mcts_rollout_depth=mcts_rollout_depth,
    )
