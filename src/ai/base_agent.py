from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import chess


@dataclass
class AgentStats:
    algorithm: str
    elapsed_time: float = 0.0
    nodes_searched: int = 0
    iterations: int = 0
    depth: int = 0
    rollout_depth: int = 0
    score: float | None = None
    selected_move: str = ""
    extra: dict[str, str] = field(default_factory=dict)


class BaseAgent(ABC):
    def __init__(self, display_name: str) -> None:
        self.display_name = display_name
        self.last_stats = AgentStats(algorithm=display_name)

    @abstractmethod
    def choose_move(self, board: chess.Board) -> chess.Move | None:
        raise NotImplementedError

    def get_last_stats(self) -> AgentStats:
        return self.last_stats
