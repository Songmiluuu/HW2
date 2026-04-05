from __future__ import annotations

from src.utils import mouse_to_square


class InputHandler:
    def handle_mouse_down(self, mouse_pos: tuple[int, int], manager) -> bool:
        square = mouse_to_square(mouse_pos)
        if square is None:
            return False
        manager.handle_human_square(square)
        return True
