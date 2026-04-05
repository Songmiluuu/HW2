from __future__ import annotations

from dataclasses import dataclass

import pygame

from src.config import PANEL_SECTION, TEXT_PRIMARY


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    font: pygame.font.Font
    base_color: tuple[int, int, int]
    hover_color: tuple[int, int, int]
    text_color: tuple[int, int, int] = TEXT_PRIMARY
    border_color: tuple[int, int, int] = PANEL_SECTION
    enabled: bool = True
    border_radius: int = 12

    def contains(self, mouse_pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface, mouse_pos: tuple[int, int]) -> None:
        hovered = self.enabled and self.rect.collidepoint(mouse_pos)
        color = self.hover_color if hovered else self.base_color
        if not self.enabled:
            color = tuple(max(40, channel - 55) for channel in color)

        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, self.border_color, self.rect, width=2, border_radius=self.border_radius)
        label_surface = self.font.render(self.label, True, self.text_color)
        label_rect = label_surface.get_rect(center=self.rect.center)
        surface.blit(label_surface, label_rect)
