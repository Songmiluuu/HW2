from __future__ import annotations

import sys

import pygame

from src.config import FPS, WINDOW_HEIGHT, WINDOW_WIDTH
from src.game_manager import GameManager
from src.input_handler import InputHandler
from src.renderer import Renderer
from src.ui.menu import MenuScene


class ChessApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Chess AI Homework 2")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.menu = MenuScene(self.screen.get_rect())
        self.renderer = Renderer(self.screen.get_rect())
        self.input_handler = InputHandler()
        self.scene = "menu"
        self.game_manager: GameManager | None = None

    def start_game(self, match_config) -> None:
        if self.game_manager is not None:
            self.game_manager.shutdown()
        self.game_manager = GameManager(match_config)
        self.scene = "game"

    def return_to_menu(self) -> None:
        if self.game_manager is not None:
            self.game_manager.shutdown()
        self.game_manager = None
        self.scene = "menu"

    def _handle_game_click(self, mouse_pos: tuple[int, int]) -> None:
        if self.game_manager is None:
            return
        if self.renderer.restart_button.contains(mouse_pos):
            self.game_manager.reset()
            return
        if self.renderer.menu_button.contains(mouse_pos):
            self.return_to_menu()
            return
        self.input_handler.handle_mouse_down(mouse_pos, self.game_manager)

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and self.scene == "game":
                        self.return_to_menu()
                    elif event.key == pygame.K_r and self.scene == "game" and self.game_manager:
                        self.game_manager.reset()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.scene == "menu":
                        match_config = self.menu.handle_event(event)
                        if match_config is not None:
                            self.start_game(match_config)
                    elif self.scene == "game":
                        self._handle_game_click(event.pos)

            if self.scene == "menu":
                self.menu.draw(self.screen)
            elif self.scene == "game" and self.game_manager is not None:
                self.game_manager.update()
                self.renderer.draw(self.screen, self.game_manager)

            pygame.display.flip()
            self.clock.tick(FPS)

        if self.game_manager is not None:
            self.game_manager.shutdown()
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    ChessApp().run()
