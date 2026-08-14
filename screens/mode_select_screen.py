"""Mode selection screen — 1 Player vs 2 Players."""

import pygame

from core.game_state import GameState
from core.constants  import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    NEON_CYAN, NEON_PINK, NEON_PURPLE, NEON_GREEN,
    NEON_ORANGE, LIGHT_GREY, MUTED_BLUE, DARK_PANEL, PANEL_BORDER,
)
from ui.button import Button
from ui.neon   import draw_glow_text


class ModeSelectScreen:
    def __init__(self, game):
        self.game = game
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT
        font = game.fonts["medium"]

        # Vertical layout — generous spacing so nothing overlaps
        # Title ~y=100, Card 1: y=200..340, Card 2: y=360..500, Back: y=560
        self.btn_1p   = Button("1 Player",  pygame.Rect(W//2 - 150, 215, 300, 65),
                               NEON_CYAN,   NEON_GREEN,  font)
        self.btn_2p   = Button("2 Players", pygame.Rect(W//2 - 150, 375, 300, 65),
                               NEON_PINK,   NEON_PURPLE, font)
        self.btn_back = Button("< Back",    pygame.Rect(W//2 - 100, 565, 200, 48),
                               MUTED_BLUE,  NEON_CYAN,   game.fonts["small"])

    def on_enter(self):
        pass

    def handle_events(self, events):
        for event in events:
            if self.btn_1p.is_clicked(event):
                self.game.mode = "1P"
                self.game.reset_scores()
                self.game.board.reset()
                self.game.change_state(GameState.PLAYING)
            elif self.btn_2p.is_clicked(event):
                self.game.mode = "2P"
                self.game.reset_scores()
                self.game.board.reset()
                self.game.change_state(GameState.PLAYING)
            elif self.btn_back.is_clicked(event):
                self.game.change_state(GameState.MENU)

    def update(self, dt):
        mouse = pygame.mouse.get_pos()
        self.btn_1p.update(mouse)
        self.btn_2p.update(mouse)
        self.btn_back.update(mouse)

    def draw(self, surface):
        W = SCREEN_WIDTH

        draw_glow_text(surface, "SELECT MODE",
                       self.game.fonts["large"], NEON_CYAN,
                       (W // 2, 120), layers=3, max_spread=4)

        # ── Card 1 ────────────────────────────────────────────────────────────
        self.btn_1p.draw(surface)
        desc1 = self.game.fonts["tiny"].render(
            "You vs Minimax AI  —  can you win?", True, MUTED_BLUE)
        surface.blit(desc1, (W // 2 - desc1.get_width() // 2, 290))

        # ── Card 2 ────────────────────────────────────────────────────────────
        self.btn_2p.draw(surface)
        desc2 = self.game.fonts["tiny"].render(
            "Two players on the same screen", True, MUTED_BLUE)
        surface.blit(desc2, (W // 2 - desc2.get_width() // 2, 450))

        # ── Back ──────────────────────────────────────────────────────────────
        self.btn_back.draw(surface)
