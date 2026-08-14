"""How to Play screen — displays all game rules."""

import pygame

from core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE, LIGHT_GREY, MUTED_BLUE,
)
from core.game_state import GameState
from ui.button import Button
from ui.neon   import draw_glow_text


RULES = [
    # (heading, [body lines])
    ("Objective",
     ["Be the first player to get three of",
      "your marks in a row."]),
    ("Taking Turns",
     ["Player 1 plays  X  (pink).",
      "Player 2 / AI plays  O  (cyan).",
      "Players alternate every turn."]),
    ("Winning",
     ["Three marks in a row — horizontal,",
      "vertical, or diagonal — wins the game.",
      "The winning line glows yellow."]),
    ("Draw",
     ["If all 9 cells are filled with no winner,",
      "the game is a draw."]),
    ("1-Player Mode",
     ["The AI picks a random empty cell.",
      "It moves automatically after your turn."]),
]


class HowToPlayScreen:
    def __init__(self, game):
        self.game = game
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT

        self.back_btn = Button(
            "< Back",
            pygame.Rect(W // 2 - 80, H - 70, 160, 45),
            MUTED_BLUE, NEON_PINK,
            game.fonts["small"],
        )

    def on_enter(self):
        pass

    def handle_events(self, events):
        for event in events:
            if self.back_btn.is_clicked(event):
                self.game.change_state(GameState.MENU)

    def update(self, dt):
        self.back_btn.update(pygame.mouse.get_pos())

    def draw(self, surface):
        W = SCREEN_WIDTH

        draw_glow_text(surface, "HOW TO PLAY",
                       self.game.fonts["large"], NEON_CYAN,
                       (W // 2, 50), layers=3, max_spread=5)

        y = 105
        for heading, lines in RULES:
            # Heading
            h_surf = self.game.fonts["small"].render(f">>  {heading}", True, NEON_YELLOW)
            surface.blit(h_surf, (50, y))
            y += h_surf.get_height() + 4

            # Body lines
            for line in lines:
                b_surf = self.game.fonts["tiny"].render(line, True, LIGHT_GREY)
                surface.blit(b_surf, (70, y))
                y += b_surf.get_height() + 2
            y += 12   # gap between sections

        self.back_btn.draw(surface)
