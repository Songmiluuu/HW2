from __future__ import annotations

import pygame

from src.config import (
    ACCENT,
    ACCENT_HOVER,
    BACKGROUND_COLOR,
    DEFAULT_ALPHA_BETA_DEPTH,
    DEFAULT_MCTS_ITERATIONS,
    DEFAULT_MCTS_ROLLOUT_DEPTH,
    DEFAULT_MCTS_TIME_LIMIT,
    MCTS_ITERATION_STEP,
    MCTS_ROLLOUT_STEP,
    MCTS_TIME_STEP,
    MAX_ALPHA_BETA_DEPTH,
    MAX_MCTS_ITERATIONS,
    MAX_MCTS_ROLLOUT_DEPTH,
    MAX_MCTS_TIME_LIMIT,
    MIN_ALPHA_BETA_DEPTH,
    MIN_MCTS_ITERATIONS,
    MIN_MCTS_ROLLOUT_DEPTH,
    MIN_MCTS_TIME_LIMIT,
    MODE_BUTTONS,
    PANEL_BACKGROUND,
    PANEL_SECTION,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    WARNING,
    create_match_config,
)
from src.ui.buttons import Button


class MenuScene:
    def __init__(self, screen_rect: pygame.Rect) -> None:
        self.screen_rect = screen_rect
        self.title_font = pygame.font.SysFont("cambria", 40, bold=True)
        self.section_font = pygame.font.SysFont("verdana", 17, bold=True)
        self.body_font = pygame.font.SysFont("verdana", 17)
        self.small_font = pygame.font.SysFont("verdana", 14)
        self.value_font = pygame.font.SysFont("verdana", 16, bold=True)

        self.header_rect = pygame.Rect(42, 32, 928, 88)
        self.left_panel = pygame.Rect(42, 146, 410, 546)
        self.right_panel = pygame.Rect(474, 146, 496, 546)

        self.human_side = "white"
        self.alpha_beta_depth = DEFAULT_ALPHA_BETA_DEPTH
        self.mcts_limit_mode = "iterations"
        self.mcts_iterations = DEFAULT_MCTS_ITERATIONS
        self.mcts_time_limit = DEFAULT_MCTS_TIME_LIMIT
        self.mcts_rollout_depth = DEFAULT_MCTS_ROLLOUT_DEPTH

        self.mode_buttons: dict[str, Button] = {}
        self.control_buttons: dict[str, Button] = {}
        self._build_layout()

    def _build_layout(self) -> None:
        mode_x = self.left_panel.x + 24
        mode_y = self.left_panel.y + 58
        mode_width = self.left_panel.width - 48
        mode_height = 58
        mode_gap = 18

        for index, (mode_key, label) in enumerate(MODE_BUTTONS):
            rect = pygame.Rect(mode_x, mode_y + index * (mode_height + mode_gap), mode_width, mode_height)
            self.mode_buttons[mode_key] = Button(
                rect=rect,
                label=label,
                font=self.body_font,
                base_color=ACCENT,
                hover_color=ACCENT_HOVER,
            )

        row_top = self.right_panel.y + 58
        row_gap = 56
        row_positions = {
            "side_toggle": row_top,
            "depth": row_top + row_gap,
            "iterations": row_top + row_gap * 2,
            "time": row_top + row_gap * 3,
            "rollout": row_top + row_gap * 4,
            "limit_toggle": row_top + row_gap * 5,
        }

        button_size = 36
        minus_x = self.right_panel.right - 116
        plus_x = self.right_panel.right - 64
        side_toggle_x = self.right_panel.right - 134
        switch_x = self.right_panel.right - 134

        for key, y_pos in (
            ("depth_minus", row_positions["depth"]),
            ("depth_plus", row_positions["depth"]),
            ("iter_minus", row_positions["iterations"]),
            ("iter_plus", row_positions["iterations"]),
            ("time_minus", row_positions["time"]),
            ("time_plus", row_positions["time"]),
            ("rollout_minus", row_positions["rollout"]),
            ("rollout_plus", row_positions["rollout"]),
        ):
            is_minus = key.endswith("minus")
            self.control_buttons[key] = Button(
                rect=pygame.Rect(minus_x if is_minus else plus_x, y_pos + 8, button_size, button_size),
                label="-" if is_minus else "+",
                font=self.body_font,
                base_color=PANEL_SECTION,
                hover_color=ACCENT,
            )

        self.control_buttons["side_toggle"] = Button(
            rect=pygame.Rect(side_toggle_x, row_positions["side_toggle"] + 5, 110, 38),
            label="Toggle",
            font=self.small_font,
            base_color=PANEL_SECTION,
            hover_color=SUCCESS,
        )
        self.control_buttons["limit_toggle"] = Button(
            rect=pygame.Rect(switch_x, row_positions["limit_toggle"] + 5, 110, 38),
            label="Switch",
            font=self.small_font,
            base_color=PANEL_SECTION,
            hover_color=WARNING,
        )

    def handle_event(self, event: pygame.event.Event) -> object | None:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None

        mouse_pos = event.pos
        for mode_key, button in self.mode_buttons.items():
            if button.contains(mouse_pos):
                return create_match_config(
                    mode_key=mode_key,
                    human_side=self.human_side,
                    alpha_beta_depth=self.alpha_beta_depth,
                    mcts_limit_mode=self.mcts_limit_mode,
                    mcts_iterations=self.mcts_iterations,
                    mcts_time_limit=self.mcts_time_limit,
                    mcts_rollout_depth=self.mcts_rollout_depth,
                )

        if self.control_buttons["side_toggle"].contains(mouse_pos):
            self.human_side = "black" if self.human_side == "white" else "white"
        elif self.control_buttons["limit_toggle"].contains(mouse_pos):
            self.mcts_limit_mode = "time" if self.mcts_limit_mode == "iterations" else "iterations"
        elif self.control_buttons["depth_minus"].contains(mouse_pos):
            self.alpha_beta_depth = max(MIN_ALPHA_BETA_DEPTH, self.alpha_beta_depth - 1)
        elif self.control_buttons["depth_plus"].contains(mouse_pos):
            self.alpha_beta_depth = min(MAX_ALPHA_BETA_DEPTH, self.alpha_beta_depth + 1)
        elif self.control_buttons["iter_minus"].contains(mouse_pos):
            self.mcts_iterations = max(MIN_MCTS_ITERATIONS, self.mcts_iterations - MCTS_ITERATION_STEP)
        elif self.control_buttons["iter_plus"].contains(mouse_pos):
            self.mcts_iterations = min(MAX_MCTS_ITERATIONS, self.mcts_iterations + MCTS_ITERATION_STEP)
        elif self.control_buttons["time_minus"].contains(mouse_pos):
            self.mcts_time_limit = max(
                MIN_MCTS_TIME_LIMIT,
                round(self.mcts_time_limit - MCTS_TIME_STEP, 1),
            )
        elif self.control_buttons["time_plus"].contains(mouse_pos):
            self.mcts_time_limit = min(
                MAX_MCTS_TIME_LIMIT,
                round(self.mcts_time_limit + MCTS_TIME_STEP, 1),
            )
        elif self.control_buttons["rollout_minus"].contains(mouse_pos):
            self.mcts_rollout_depth = max(
                MIN_MCTS_ROLLOUT_DEPTH,
                self.mcts_rollout_depth - MCTS_ROLLOUT_STEP,
            )
        elif self.control_buttons["rollout_plus"].contains(mouse_pos):
            self.mcts_rollout_depth = min(
                MAX_MCTS_ROLLOUT_DEPTH,
                self.mcts_rollout_depth + MCTS_ROLLOUT_STEP,
            )

        return None

    def _draw_value_chip(
        self,
        surface: pygame.Surface,
        text: str,
        rect: pygame.Rect,
        active: bool = True,
    ) -> None:
        fill_color = (46, 57, 70) if active else PANEL_SECTION
        text_color = TEXT_PRIMARY if active else TEXT_MUTED
        pygame.draw.rect(surface, fill_color, rect, border_radius=12)
        pygame.draw.rect(surface, (58, 72, 88), rect, width=2, border_radius=12)
        value_surface = self.value_font.render(text, True, text_color)
        value_rect = value_surface.get_rect(center=rect.center)
        surface.blit(value_surface, value_rect)

    def _draw_row_background(self, surface: pygame.Surface, rect: pygame.Rect, active: bool = True) -> None:
        fill_color = (34, 41, 50) if active else (30, 36, 44)
        border_color = (50, 60, 72)
        pygame.draw.rect(surface, fill_color, rect, border_radius=14)
        pygame.draw.rect(surface, border_color, rect, width=1, border_radius=14)

    def _draw_setting_row(
        self,
        surface: pygame.Surface,
        y_pos: int,
        label: str,
        value: str,
        minus_button: Button | None = None,
        plus_button: Button | None = None,
        action_button: Button | None = None,
        active: bool = True,
    ) -> None:
        row_rect = pygame.Rect(self.right_panel.x + 14, y_pos, self.right_panel.width - 28, 52)
        self._draw_row_background(surface, row_rect, active=active)

        label_color = TEXT_PRIMARY if active else TEXT_MUTED
        label_surface = self.body_font.render(label, True, label_color)
        surface.blit(label_surface, (row_rect.x + 14, row_rect.y + 14))

        if action_button is not None:
            chip_rect = pygame.Rect(row_rect.right - 238, row_rect.y + 8, 108, 36)
            self._draw_value_chip(surface, value, chip_rect, active=active)
            action_button.enabled = active
            action_button.draw(surface, pygame.mouse.get_pos())
            return

        chip_rect = pygame.Rect(row_rect.right - 166, row_rect.y + 8, 56, 36)
        self._draw_value_chip(surface, value, chip_rect, active=active)

        mouse_pos = pygame.mouse.get_pos()
        if minus_button is not None:
            minus_button.enabled = active
            minus_button.draw(surface, mouse_pos)
        if plus_button is not None:
            plus_button.enabled = active
            plus_button.draw(surface, mouse_pos)

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(BACKGROUND_COLOR)
        mouse_pos = pygame.mouse.get_pos()

        pygame.draw.rect(surface, PANEL_BACKGROUND, self.header_rect, border_radius=22)
        pygame.draw.rect(surface, PANEL_SECTION, self.header_rect, width=2, border_radius=22)
        pygame.draw.rect(surface, PANEL_BACKGROUND, self.left_panel, border_radius=20)
        pygame.draw.rect(surface, PANEL_BACKGROUND, self.right_panel, border_radius=20)

        eyebrow_surface = self.small_font.render("INTRODUCTION TO ARTIFICIAL INTELLIGENCE", True, ACCENT)
        title_surface = self.title_font.render("Chess AI Homework 2", True, TEXT_PRIMARY)
        surface.blit(eyebrow_surface, (66, 46))
        surface.blit(title_surface, (66, 62))

        left_title = self.section_font.render("Choose Mode", True, TEXT_PRIMARY)
        surface.blit(left_title, (self.left_panel.x + 24, self.left_panel.y + 18))
        for button in self.mode_buttons.values():
            button.draw(surface, mouse_pos)

        right_title = self.section_font.render("Match Settings", True, TEXT_PRIMARY)
        surface.blit(right_title, (self.right_panel.x + 24, self.right_panel.y + 18))

        row_top = self.right_panel.y + 58
        row_gap = 56
        self._draw_setting_row(
            surface,
            row_top,
            "Human side",
            self.human_side.title(),
            action_button=self.control_buttons["side_toggle"],
        )
        self._draw_setting_row(
            surface,
            row_top + row_gap,
            "Alpha-Beta depth",
            str(self.alpha_beta_depth),
            minus_button=self.control_buttons["depth_minus"],
            plus_button=self.control_buttons["depth_plus"],
        )
        self._draw_setting_row(
            surface,
            row_top + row_gap * 2,
            "MCTS iterations",
            str(self.mcts_iterations),
            minus_button=self.control_buttons["iter_minus"],
            plus_button=self.control_buttons["iter_plus"],
            active=self.mcts_limit_mode == "iterations",
        )
        self._draw_setting_row(
            surface,
            row_top + row_gap * 3,
            "MCTS time budget",
            f"{self.mcts_time_limit:.1f}s",
            minus_button=self.control_buttons["time_minus"],
            plus_button=self.control_buttons["time_plus"],
            active=self.mcts_limit_mode == "time",
        )
        self._draw_setting_row(
            surface,
            row_top + row_gap * 4,
            "Rollout depth",
            str(self.mcts_rollout_depth),
            minus_button=self.control_buttons["rollout_minus"],
            plus_button=self.control_buttons["rollout_plus"],
        )
        self._draw_setting_row(
            surface,
            row_top + row_gap * 5,
            "MCTS limit mode",
            self.mcts_limit_mode.title(),
            action_button=self.control_buttons["limit_toggle"],
        )
