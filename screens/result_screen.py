"""
Result screen — winner/draw announcement, dimmed board, Play Again / Main Menu.
"""

import pygame

from core.game_state import GameState
from core.board      import Board
from core.constants  import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    NEON_CYAN, NEON_PINK, NEON_YELLOW, NEON_GREEN, NEON_PURPLE, NEON_ORANGE,
    WHITE, LIGHT_GREY, MUTED_BLUE, DARK_BG,
)
from ui.board_renderer import draw_board
from ui.button         import Button
from ui.neon           import draw_glow_text


class ResultScreen:
    def __init__(self, game):
        self.game = game
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT
        fm = game.fonts["medium"]

        self.play_again_btn = Button(
            "Play Again",
            pygame.Rect(W // 2 - 145, H - 165, 290, 58),
            NEON_GREEN, NEON_CYAN, fm,
        )
        self.main_menu_btn = Button(
            "Main Menu",
            pygame.Rect(W // 2 - 145, H - 95, 290, 58),
            NEON_PURPLE, NEON_PINK, fm,
        )

    def on_enter(self):
        pass

    def handle_events(self, events):
        for event in events:
            if self.play_again_btn.is_clicked(event):
                self.game.board.reset()
                self.game.change_state(GameState.PLAYING)
            elif self.main_menu_btn.is_clicked(event):
                self.game.board.reset()
                self.game.reset_scores()
                self.game.mode = None
                self.game.change_state(GameState.MENU)

    def update(self, dt):
        mouse = pygame.mouse.get_pos()
        self.play_again_btn.update(mouse)
        self.main_menu_btn.update(mouse)

    def draw(self, surface: pygame.Surface):
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT
        board = self.game.board

        # Dimmed board behind the overlay
        draw_board(surface, board)

        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((8, 8, 20, 210))
        surface.blit(overlay, (0, 0))

        # ── Result message ────────────────────────────────────────────────────
        if board.winner == Board.PLAYER:
            msg, color = ("Player 1 Wins!", NEON_PINK) if self.game.mode == "2P" \
                         else ("You Win!", NEON_GREEN)
        elif board.winner == Board.AI:
            msg, color = ("Player 2 Wins!", NEON_CYAN) if self.game.mode == "2P" \
                         else ("AI Wins!", NEON_ORANGE)
        else:
            msg, color = "It's a Draw!", NEON_YELLOW

        draw_glow_text(surface, msg,
                       self.game.fonts["large"], color,
                       (W // 2, H // 2 - 90),
                       layers=3, max_spread=4)

        # ── Scores ────────────────────────────────────────────────────────────
        scores  = self.game.scores
        p1_wins = scores[Board.PLAYER]
        p2_wins = scores[Board.AI]
        draws   = scores["draw"]

        font = self.game.fonts["small"]
        if self.game.mode == "2P":
            p1_str = f"P1 X  {p1_wins}"
            p2_str = f"P2 O  {p2_wins}"
        else:
            p1_str = f"You X  {p1_wins}"
            p2_str = f"AI O  {p2_wins}"
        dr_str = f"Draws  {draws}"

        p1_surf = font.render(p1_str, True, NEON_PINK)
        dr_surf = font.render(dr_str, True, NEON_YELLOW)
        p2_surf = font.render(p2_str, True, NEON_CYAN)

        row_y = H // 2 - 25
        surface.blit(p1_surf, (W // 2 - 180, row_y))
        surface.blit(dr_surf, (W // 2 - dr_surf.get_width() // 2, row_y))
        surface.blit(p2_surf, (W // 2 + 180 - p2_surf.get_width(), row_y))

        # ── Buttons ───────────────────────────────────────────────────────────
        self.play_again_btn.draw(surface)
        self.main_menu_btn.draw(surface)
