"""
Central Game class — owns the Pygame window, clock, font cache,
session scores, and routes every frame to the correct screen handler.
"""

import pygame
import sys

from core.game_state import GameState
from core.board      import Board
from core.constants  import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, DARK_BG,
)

# Screen handlers are imported lazily inside methods to avoid circular imports,
# but we import them at module level here — they only import from core/ui.
from screens.menu_screen      import MenuScreen
from screens.mode_select_screen import ModeSelectScreen
from screens.how_to_play_screen import HowToPlayScreen
from screens.game_screen      import GameScreen
from screens.result_screen    import ResultScreen


class Game:
    """Main application object."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Tic-Tac-Toe  ·  Neon Edition")

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock  = pygame.time.Clock()

        # ── Font cache ────────────────────────────────────────────────────────
        # We use the system default font so no font files are needed.
        self.fonts = {
            "title" : pygame.font.SysFont("segoeui", 64, bold=True),
            "large" : pygame.font.SysFont("segoeui", 48, bold=True),
            "medium": pygame.font.SysFont("segoeui", 32),
            "small" : pygame.font.SysFont("segoeui", 24),
            "tiny"  : pygame.font.SysFont("segoeui", 18),
        }

        # ── State machine ─────────────────────────────────────────────────────
        self.state      = GameState.MENU
        self.mode       = None          # "1P" | "2P"
        self.board      = Board()

        # ── Session scores  {Board.PLAYER: int, Board.AI: int, "draw": int} ──
        self.scores = {Board.PLAYER: 0, Board.AI: 0, "draw": 0}

        # ── Screen handlers ───────────────────────────────────────────────────
        self.screens = {
            GameState.MENU       : MenuScreen(self),
            GameState.MODE_SELECT: ModeSelectScreen(self),
            GameState.HOW_TO_PLAY: HowToPlayScreen(self),
            GameState.PLAYING    : GameScreen(self),
            GameState.RESULT     : ResultScreen(self),
        }

    # ── Public state helpers ──────────────────────────────────────────────────

    def change_state(self, new_state: GameState):
        self.state = new_state
        # Notify the new screen it's becoming active
        handler = self.screens.get(new_state)
        if handler and hasattr(handler, "on_enter"):
            handler.on_enter()

    def reset_scores(self):
        self.scores = {Board.PLAYER: 0, Board.AI: 0, "draw": 0}

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        while True:
            dt     = self.clock.tick(FPS)
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            handler = self.screens[self.state]
            handler.handle_events(events)
            handler.update(dt)

            self.screen.fill(DARK_BG)
            handler.draw(self.screen)

            pygame.display.flip()
