from __future__ import annotations

import math
from dataclasses import dataclass, field

import chess


@dataclass
class MCTSNode:
    board: chess.Board
    parent: MCTSNode | None = None
    move: chess.Move | None = None
    children: list["MCTSNode"] = field(default_factory=list)
    visits: int = 0
    total_value: float = 0.0
    untried_moves: list[chess.Move] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.untried_moves:
            self.untried_moves = list(self.board.legal_moves)

    @property
    def player_just_moved(self) -> chess.Color:
        return not self.board.turn

    @property
    def is_terminal(self) -> bool:
        return self.board.is_game_over(claim_draw=True)

    @property
    def average_value(self) -> float:
        if self.visits == 0:
            return 0.0
        return self.total_value / self.visits

    def is_fully_expanded(self) -> bool:
        return len(self.untried_moves) == 0

    def uct_score(self, exploration_constant: float) -> float:
        if self.visits == 0 or self.parent is None:
            return float("inf")
        exploitation = self.average_value
        exploration = exploration_constant * math.sqrt(
            math.log(max(1, self.parent.visits)) / self.visits
        )
        return exploitation + exploration

    def best_child(self, exploration_constant: float) -> "MCTSNode":
        return max(self.children, key=lambda child: child.uct_score(exploration_constant))

    def add_child(self, move: chess.Move, board: chess.Board) -> "MCTSNode":
        child = MCTSNode(board=board, parent=self, move=move)
        self.children.append(child)
        return child

    def update(self, white_score: float) -> None:
        self.visits += 1
        if self.player_just_moved == chess.WHITE:
            self.total_value += white_score
        else:
            self.total_value += 1.0 - white_score
