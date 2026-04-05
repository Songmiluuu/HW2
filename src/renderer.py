from __future__ import annotations

import chess
import pygame

from src.config import (
    ACCENT,
    BOARD_ORIGIN_X,
    BOARD_ORIGIN_Y,
    BOARD_SIZE,
    DARK_SQUARE,
    HIGHLIGHT_CAPTURE,
    HIGHLIGHT_LAST_MOVE,
    HIGHLIGHT_SELECTED,
    HIGHLIGHT_TARGET,
    LIGHT_SQUARE,
    PANEL_ORIGIN_X,
    PANEL_ORIGIN_Y,
    PANEL_WIDTH,
    SQUARE_SIZE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    WARNING,
)
from src.ui.buttons import Button
from src.ui.panels import draw_endgame_overlay, draw_info_panel
from src.utils import square_to_screen


class Renderer:
    def __init__(self, screen_rect: pygame.Rect) -> None:
        self.screen_rect = screen_rect
        self.board_rect = pygame.Rect(BOARD_ORIGIN_X, BOARD_ORIGIN_Y, BOARD_SIZE, BOARD_SIZE)
        self.panel_rect = pygame.Rect(PANEL_ORIGIN_X, PANEL_ORIGIN_Y, PANEL_WIDTH, screen_rect.height - 40)
        self.fonts = {
            "title": pygame.font.SysFont("georgia", 24, bold=True),
            "body": pygame.font.SysFont("verdana", 18),
            "small": pygame.font.SysFont("verdana", 15),
        }
        self.piece_images = self._load_piece_images()
        self.restart_button = Button(
            rect=pygame.Rect(self.panel_rect.x + 18, self.panel_rect.y + 122, 118, 42),
            label="Restart",
            font=self.fonts["body"],
            base_color=WARNING,
            hover_color=ACCENT,
        )
        self.menu_button = Button(
            rect=pygame.Rect(self.panel_rect.x + 154, self.panel_rect.y + 122, 128, 42),
            label="Back to Menu",
            font=self.fonts["body"],
            base_color=(92, 99, 112),
            hover_color=ACCENT,
        )

    def _load_piece_images(self) -> dict[str, pygame.Surface]:
        images: dict[str, pygame.Surface] = {}
        target_size = int(SQUARE_SIZE * 0.84)
        for symbol in "PNBRQKpnbrqk":
            images[symbol] = self._build_piece_icon(symbol, target_size)
        return images

    def _piece_palette(self, symbol: str) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
        if symbol.isupper():
            return (245, 247, 250), (31, 42, 56), (216, 223, 231)
        return (38, 46, 58), (235, 239, 243), (82, 94, 108)

    def _build_piece_icon(self, symbol: str, size: int) -> pygame.Surface:
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        fill_color, outline_color, accent_color = self._piece_palette(symbol)
        outline_width = max(2, size // 24)
        shadow = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.ellipse(
            shadow,
            (8, 12, 20, 72),
            pygame.Rect(int(size * 0.18), int(size * 0.79), int(size * 0.64), int(size * 0.12)),
        )
        surface.blit(shadow, (0, 0))

        piece_type = symbol.upper()
        if piece_type == "P":
            self._draw_pawn(surface, size, fill_color, outline_color, accent_color, outline_width)
        elif piece_type == "R":
            self._draw_rook(surface, size, fill_color, outline_color, accent_color, outline_width)
        elif piece_type == "N":
            self._draw_knight(surface, size, fill_color, outline_color, accent_color, outline_width)
        elif piece_type == "B":
            self._draw_bishop(surface, size, fill_color, outline_color, accent_color, outline_width)
        elif piece_type == "Q":
            self._draw_queen(surface, size, fill_color, outline_color, accent_color, outline_width)
        else:
            self._draw_king(surface, size, fill_color, outline_color, accent_color, outline_width)
        return surface

    def _draw_piece_base(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        lower = pygame.Rect(int(size * 0.24), int(size * 0.72), int(size * 0.52), int(size * 0.08))
        base = pygame.Rect(int(size * 0.16), int(size * 0.80), int(size * 0.68), int(size * 0.11))
        pygame.draw.ellipse(surface, fill_color, lower)
        pygame.draw.ellipse(surface, outline_color, lower, width=outline_width)
        pygame.draw.ellipse(surface, fill_color, base)
        pygame.draw.ellipse(surface, outline_color, base, width=outline_width)

    def _draw_pawn(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        pygame.draw.circle(surface, fill_color, (size // 2, int(size * 0.26)), int(size * 0.11))
        pygame.draw.circle(surface, outline_color, (size // 2, int(size * 0.26)), int(size * 0.11), width=outline_width)
        body = pygame.Rect(int(size * 0.33), int(size * 0.38), int(size * 0.34), int(size * 0.28))
        pygame.draw.ellipse(surface, fill_color, body)
        pygame.draw.ellipse(surface, outline_color, body, width=outline_width)
        collar = pygame.Rect(int(size * 0.37), int(size * 0.33), int(size * 0.26), int(size * 0.08))
        pygame.draw.ellipse(surface, accent_color, collar)
        pygame.draw.ellipse(surface, outline_color, collar, width=outline_width)
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_rook(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        tower = pygame.Rect(int(size * 0.27), int(size * 0.26), int(size * 0.46), int(size * 0.43))
        pygame.draw.rect(surface, fill_color, tower, border_radius=size // 18)
        pygame.draw.rect(surface, outline_color, tower, width=outline_width, border_radius=size // 18)
        crenel_width = int(size * 0.09)
        crenel_y = int(size * 0.18)
        for offset in (0.27, 0.405, 0.54, 0.675):
            crenel = pygame.Rect(int(size * offset), crenel_y, crenel_width, int(size * 0.12))
            pygame.draw.rect(surface, fill_color, crenel, border_radius=size // 28)
            pygame.draw.rect(surface, outline_color, crenel, width=outline_width, border_radius=size // 28)
        belt = pygame.Rect(int(size * 0.29), int(size * 0.51), int(size * 0.42), int(size * 0.07))
        pygame.draw.rect(surface, accent_color, belt, border_radius=size // 30)
        pygame.draw.rect(surface, outline_color, belt, width=outline_width, border_radius=size // 30)
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_knight(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        points = [
            (int(size * 0.70), int(size * 0.24)),
            (int(size * 0.56), int(size * 0.18)),
            (int(size * 0.40), int(size * 0.23)),
            (int(size * 0.34), int(size * 0.35)),
            (int(size * 0.44), int(size * 0.48)),
            (int(size * 0.32), int(size * 0.66)),
            (int(size * 0.66), int(size * 0.66)),
            (int(size * 0.70), int(size * 0.49)),
            (int(size * 0.60), int(size * 0.42)),
            (int(size * 0.66), int(size * 0.34)),
        ]
        pygame.draw.polygon(surface, fill_color, points)
        pygame.draw.polygon(surface, outline_color, points, width=outline_width)
        eye = pygame.Rect(int(size * 0.54), int(size * 0.28), int(size * 0.05), int(size * 0.05))
        pygame.draw.ellipse(surface, outline_color, eye)
        mane = [
            (int(size * 0.52), int(size * 0.23)),
            (int(size * 0.42), int(size * 0.40)),
            (int(size * 0.48), int(size * 0.58)),
        ]
        pygame.draw.lines(surface, accent_color, False, mane, width=max(2, outline_width))
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_bishop(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        head_center = (size // 2, int(size * 0.24))
        pygame.draw.circle(surface, fill_color, head_center, int(size * 0.10))
        pygame.draw.circle(surface, outline_color, head_center, int(size * 0.10), width=outline_width)
        body_points = [
            (int(size * 0.50), int(size * 0.28)),
            (int(size * 0.67), int(size * 0.52)),
            (int(size * 0.57), int(size * 0.68)),
            (int(size * 0.43), int(size * 0.68)),
            (int(size * 0.33), int(size * 0.52)),
        ]
        pygame.draw.polygon(surface, fill_color, body_points)
        pygame.draw.polygon(surface, outline_color, body_points, width=outline_width)
        pygame.draw.line(
            surface,
            accent_color,
            (int(size * 0.46), int(size * 0.17)),
            (int(size * 0.58), int(size * 0.49)),
            width=max(2, outline_width),
        )
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_queen(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        crown_points = [
            (int(size * 0.28), int(size * 0.44)),
            (int(size * 0.36), int(size * 0.26)),
            (int(size * 0.46), int(size * 0.42)),
            (int(size * 0.50), int(size * 0.22)),
            (int(size * 0.54), int(size * 0.42)),
            (int(size * 0.64), int(size * 0.26)),
            (int(size * 0.72), int(size * 0.44)),
            (int(size * 0.66), int(size * 0.66)),
            (int(size * 0.34), int(size * 0.66)),
        ]
        pygame.draw.polygon(surface, fill_color, crown_points)
        pygame.draw.polygon(surface, outline_color, crown_points, width=outline_width)
        for cx in (0.36, 0.50, 0.64):
            pygame.draw.circle(surface, accent_color, (int(size * cx), int(size * 0.20)), int(size * 0.04))
            pygame.draw.circle(surface, outline_color, (int(size * cx), int(size * 0.20)), int(size * 0.04), width=outline_width)
        band = pygame.Rect(int(size * 0.30), int(size * 0.58), int(size * 0.40), int(size * 0.08))
        pygame.draw.rect(surface, accent_color, band, border_radius=size // 28)
        pygame.draw.rect(surface, outline_color, band, width=outline_width, border_radius=size // 28)
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_king(
        self,
        surface: pygame.Surface,
        size: int,
        fill_color: tuple[int, int, int],
        outline_color: tuple[int, int, int],
        accent_color: tuple[int, int, int],
        outline_width: int,
    ) -> None:
        body = pygame.Rect(int(size * 0.34), int(size * 0.26), int(size * 0.32), int(size * 0.42))
        pygame.draw.ellipse(surface, fill_color, body)
        pygame.draw.ellipse(surface, outline_color, body, width=outline_width)
        band = pygame.Rect(int(size * 0.32), int(size * 0.53), int(size * 0.36), int(size * 0.08))
        pygame.draw.rect(surface, accent_color, band, border_radius=size // 28)
        pygame.draw.rect(surface, outline_color, band, width=outline_width, border_radius=size // 28)
        pygame.draw.line(
            surface,
            outline_color,
            (size // 2, int(size * 0.12)),
            (size // 2, int(size * 0.27)),
            width=max(3, outline_width),
        )
        pygame.draw.line(
            surface,
            outline_color,
            (int(size * 0.44), int(size * 0.17)),
            (int(size * 0.56), int(size * 0.17)),
            width=max(3, outline_width),
        )
        crown = pygame.Rect(int(size * 0.42), int(size * 0.19), int(size * 0.16), int(size * 0.07))
        pygame.draw.rect(surface, fill_color, crown, border_radius=size // 32)
        pygame.draw.rect(surface, outline_color, crown, width=outline_width, border_radius=size // 32)
        self._draw_piece_base(surface, size, fill_color, outline_color, outline_width)

    def _draw_square(self, surface: pygame.Surface, square: chess.Square, color: tuple[int, int, int]) -> pygame.Rect:
        x_pos, y_pos = square_to_screen(square)
        rect = pygame.Rect(x_pos, y_pos, SQUARE_SIZE, SQUARE_SIZE)
        pygame.draw.rect(surface, color, rect)
        return rect

    def _draw_board(self, surface: pygame.Surface) -> None:
        for rank in range(8):
            for file_index in range(8):
                square = chess.square(file_index, 7 - rank)
                color = LIGHT_SQUARE if (file_index + rank) % 2 == 0 else DARK_SQUARE
                self._draw_square(surface, square, color)

        board_outline = self.board_rect.inflate(4, 4)
        pygame.draw.rect(surface, (60, 67, 80), board_outline, width=4, border_radius=4)

        for file_index, file_char in enumerate("abcdefgh"):
            text = self.fonts["small"].render(file_char, True, TEXT_MUTED)
            x_pos = BOARD_ORIGIN_X + file_index * SQUARE_SIZE + SQUARE_SIZE - 16
            y_pos = BOARD_ORIGIN_Y + BOARD_SIZE + 4
            surface.blit(text, (x_pos, y_pos))
        for rank in range(8):
            text = self.fonts["small"].render(str(8 - rank), True, TEXT_MUTED)
            x_pos = BOARD_ORIGIN_X - 16
            y_pos = BOARD_ORIGIN_Y + rank * SQUARE_SIZE + 6
            surface.blit(text, (x_pos, y_pos))

    def _draw_highlights(self, surface: pygame.Surface, manager) -> None:
        overlay = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)

        if manager.last_move is not None:
            for square in (manager.last_move.from_square, manager.last_move.to_square):
                overlay.fill(HIGHLIGHT_LAST_MOVE)
                surface.blit(overlay, square_to_screen(square))

        if manager.selected_square is not None:
            overlay.fill(HIGHLIGHT_SELECTED)
            surface.blit(overlay, square_to_screen(manager.selected_square))

        for move in manager.legal_moves_for_selection:
            target_rect = pygame.Rect(*square_to_screen(move.to_square), SQUARE_SIZE, SQUARE_SIZE)
            if manager.board.is_capture(move):
                capture_overlay = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                capture_overlay.fill(HIGHLIGHT_CAPTURE)
                surface.blit(capture_overlay, target_rect.topleft)
                pygame.draw.rect(surface, HIGHLIGHT_CAPTURE[:3], target_rect, width=4, border_radius=6)
            else:
                pygame.draw.circle(surface, HIGHLIGHT_TARGET[:3], target_rect.center, 10)

    def _draw_pieces(self, surface: pygame.Surface, board: chess.Board) -> None:
        for square, piece in board.piece_map().items():
            image = self.piece_images[piece.symbol()]
            x_pos, y_pos = square_to_screen(square)
            image_rect = image.get_rect(center=(x_pos + SQUARE_SIZE // 2, y_pos + SQUARE_SIZE // 2))
            surface.blit(image, image_rect)

    def draw(self, surface: pygame.Surface, manager) -> None:
        surface.fill((14, 18, 24))
        self._draw_board(surface)
        self._draw_highlights(surface, manager)
        self._draw_pieces(surface, manager.board)

        header = self.fonts["title"].render("Chess Board", True, TEXT_PRIMARY)
        surface.blit(header, (BOARD_ORIGIN_X, 10))

        if manager.board.is_check():
            warning = self.fonts["small"].render("Check on board", True, WARNING)
            surface.blit(warning, (BOARD_ORIGIN_X + 160, 16))

        draw_info_panel(
            surface=surface,
            panel_rect=self.panel_rect,
            manager=manager,
            fonts=self.fonts,
            restart_button=self.restart_button,
            menu_button=self.menu_button,
        )

        if manager.is_game_over:
            draw_endgame_overlay(
                surface=surface,
                board_rect=self.board_rect,
                message=manager.status_text,
                subtitle="Use Restart to replay or Back to Menu to switch mode.",
                fonts=self.fonts,
            )
