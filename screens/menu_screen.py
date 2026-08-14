"""Main menu screen."""

import pygame
import sys

from core.game_state import GameState
from core.constants  import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    NEON_CYAN, NEON_PINK, NEON_PURPLE, NEON_GREEN,
    LIGHT_GREY, MUTED_BLUE, DARK_PANEL, PANEL_BORDER,
)
from ui.button import Button
from ui.neon   import draw_glow_text


class MenuScreen:
    def __init__(self, game):
        self.game  = game
        self._tick = 0

        W, H = SCREEN_WIDTH, SCREEN_HEIGHT
        fm = game.fonts["medium"]
        fs = game.fonts["small"]

        self.buttons = [
            Button("Play",        pygame.Rect(W//2 - 130, 310, 260, 60), NEON_GREEN,  NEON_CYAN,   fm),
            Button("How to Play", pygame.Rect(W//2 - 130, 395, 260, 60), NEON_PURPLE, NEON_PINK,   fm),
            Button("Quit",        pygame.Rect(W//2 - 110, 480, 220, 52), MUTED_BLUE,  NEON_PINK,   fs),
        ]

    def on_enter(self):
        self._tick = 0

    def handle_events(self, events):
        for event in events:
            if self.buttons[0].is_clicked(event):
                self.game.change_state(GameState.MODE_SELECT)
            elif self.buttons[1].is_clicked(event):
                self.game.change_state(GameState.HOW_TO_PLAY)
            elif self.buttons[2].is_clicked(event):
                pygame.quit()
                sys.exit()

    def update(self, dt):
        self._tick += dt
        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(mouse)

    def draw(self, surface):
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT

        # Pulse the title between two cyan shades
        t     = (self._tick % 3000) / 3000          # 0 to 1 over 3 s
        pulse = 0.5 - 0.5 * __import__('math').cos(t * 2 * 3.14159)
        title_color = (
            int(0),
            int(180 + 75 * pulse),
            int(200 + 55 * pulse),
        )

        draw_glow_text(surface, "TIC-TAC-TOE",
                       self.game.fonts["title"], title_color,
                       (W // 2, 165), layers=3, max_spread=4)

        # X  O  decorations flanking the subtitle
        sub_font = self.game.fonts["medium"]
        x_surf = sub_font.render("X", True, NEON_PINK)
        o_surf = sub_font.render("O", True, NEON_CYAN)
        sub    = self.game.fonts["small"].render("Neon Edition", True, MUTED_BLUE)
        cy     = 235
        cx     = W // 2
        surface.blit(sub,   (cx - sub.get_width() // 2, cy))
        surface.blit(x_surf, (cx - sub.get_width() // 2 - x_surf.get_width() - 10, cy - 2))
        surface.blit(o_surf, (cx + sub.get_width() // 2 + 10, cy - 2))

        for btn in self.buttons:
            btn.draw(surface)

        footer = self.game.fonts["tiny"].render(
            "Single-player  |  Two-player  |  Local", True, (60, 60, 95))
        surface.blit(footer, (W // 2 - footer.get_width() // 2, H - 35))
