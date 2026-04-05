from __future__ import annotations

from typing import Iterable

import chess
import pygame

from src.ai.base_agent import AgentStats
from src.config import (
    DANGER,
    OVERLAY,
    PANEL_BACKGROUND,
    PANEL_SECTION,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    WARNING,
)
from src.utils import chunk_move_history, format_player_label


def _draw_lines(
    surface: pygame.Surface,
    lines: Iterable[str],
    start_pos: tuple[int, int],
    font: pygame.font.Font,
    color: tuple[int, int, int],
    line_height: int = 20,
) -> int:
    x_pos, y_pos = start_pos
    for line in lines:
        text_surface = font.render(line, True, color)
        surface.blit(text_surface, (x_pos, y_pos))
        y_pos += line_height
    return y_pos


def _agent_lines(
    agent_label: str,
    player_type: str,
    stats: AgentStats | None,
) -> list[str]:
    lines = [f"{agent_label}: {format_player_label(player_type)}"]
    if player_type == "human":
        lines.append("Manual input")
        return lines
    if stats is None or not stats.selected_move:
        lines.append("No completed move yet")
        return lines

    lines.append(f"Last move: {stats.selected_move}")
    lines.append(f"Think time: {stats.elapsed_time:.3f}s")
    if stats.depth:
        lines.append(f"Depth: {stats.depth}")
    if stats.nodes_searched:
        lines.append(f"Nodes: {stats.nodes_searched:,}")
    if stats.iterations:
        lines.append(f"Iterations: {stats.iterations:,}")
    if stats.rollout_depth:
        lines.append(f"Rollout depth: {stats.rollout_depth}")
    if stats.score is not None:
        if stats.algorithm == "MCTS":
            lines.append(f"Estimated win rate: {stats.score:.1%}")
        else:
            lines.append(f"Evaluation: {stats.score:.2f}")
    return lines


def draw_info_panel(
    surface: pygame.Surface,
    panel_rect: pygame.Rect,
    manager,
    fonts: dict[str, pygame.font.Font],
    restart_button,
    menu_button,
) -> None:
    pygame.draw.rect(surface, PANEL_BACKGROUND, panel_rect, border_radius=18)
    pygame.draw.rect(surface, PANEL_SECTION, panel_rect, width=2, border_radius=18)

    mouse_pos = pygame.mouse.get_pos()
    title_font = fonts["title"]
    body_font = fonts["body"]
    small_font = fonts["small"]

    y_pos = panel_rect.y + 18
    x_pos = panel_rect.x + 18

    title = title_font.render("Match Panel", True, TEXT_PRIMARY)
    surface.blit(title, (x_pos, y_pos))
    y_pos += 38

    overview_lines = [
        f"Mode: {manager.config.mode_label}",
        f"Turn: {'White' if manager.board.turn == chess.WHITE else 'Black'}",
        f"Status: {manager.status_text}",
    ]
    if manager.ai_thinking and manager.thinking_color is not None:
        color_name = "White" if manager.thinking_color == chess.WHITE else "Black"
        overview_lines.append(f"Thinking... {color_name} {manager.display_name_for_color(manager.thinking_color)}")

    y_pos = _draw_lines(surface, overview_lines, (x_pos, y_pos), body_font, TEXT_PRIMARY)
    y_pos += 12

    restart_button.draw(surface, mouse_pos)
    menu_button.draw(surface, mouse_pos)
    y_pos += 60

    white_lines = _agent_lines("White", manager.config.white_player, manager.agent_stats.get(chess.WHITE))
    black_lines = _agent_lines("Black", manager.config.black_player, manager.agent_stats.get(chess.BLACK))

    pygame.draw.rect(
        surface,
        PANEL_SECTION,
        pygame.Rect(x_pos - 6, y_pos - 4, panel_rect.width - 24, 140),
        border_radius=14,
    )
    y_pos = _draw_lines(surface, white_lines, (x_pos, y_pos + 8), small_font, TEXT_PRIMARY, line_height=18)
    y_pos += 10
    y_pos = _draw_lines(surface, black_lines, (x_pos, y_pos), small_font, TEXT_PRIMARY, line_height=18)
    y_pos += 18

    history_rect = pygame.Rect(x_pos - 6, y_pos, panel_rect.width - 24, panel_rect.bottom - y_pos - 18)
    pygame.draw.rect(surface, PANEL_SECTION, history_rect, border_radius=14)
    header = body_font.render("Move History", True, TEXT_PRIMARY)
    surface.blit(header, (x_pos + 2, y_pos + 10))

    history_lines = chunk_move_history(manager.move_history)[-14:]
    if not history_lines:
        history_lines = ["No moves played yet"]
    _draw_lines(surface, history_lines, (x_pos + 2, y_pos + 38), small_font, TEXT_MUTED, line_height=17)


def draw_endgame_overlay(
    surface: pygame.Surface,
    board_rect: pygame.Rect,
    message: str,
    subtitle: str,
    fonts: dict[str, pygame.font.Font],
) -> None:
    overlay = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
    overlay.fill(OVERLAY)
    surface.blit(overlay, board_rect.topleft)

    panel = pygame.Rect(0, 0, board_rect.width - 100, 130)
    panel.center = board_rect.center
    pygame.draw.rect(surface, PANEL_BACKGROUND, panel, border_radius=18)
    pygame.draw.rect(surface, SUCCESS if "wins" in message else WARNING, panel, width=3, border_radius=18)

    title_surface = fonts["title"].render(message, True, TEXT_PRIMARY)
    title_rect = title_surface.get_rect(center=(panel.centerx, panel.centery - 18))
    surface.blit(title_surface, title_rect)

    subtitle_color = DANGER if "checkmate" in message.lower() else TEXT_MUTED
    subtitle_surface = fonts["body"].render(subtitle, True, subtitle_color)
    subtitle_rect = subtitle_surface.get_rect(center=(panel.centerx, panel.centery + 18))
    surface.blit(subtitle_surface, subtitle_rect)
