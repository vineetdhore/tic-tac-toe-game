"""
Game screen — fully playable board with turn indicator, scoreboard, and AI.

2P fix: in two-player mode both players are human.  We track current_turn as
Board.PLAYER (P1 / X) or Board.AI (P2 / O) but accept mouse clicks for
whichever human turn it currently is.
"""

import pygame

from core.game_state import GameState
from core.board      import Board
from core.constants  import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    NEON_CYAN, NEON_PINK, NEON_PURPLE, NEON_GREEN, NEON_YELLOW, NEON_ORANGE,
    WHITE, LIGHT_GREY, DIM_GREY, DARK_PANEL, PANEL_BORDER,
    BOARD_OFFSET_X, BOARD_OFFSET_Y, CELL_SIZE,
    AI_DELAY_MS, FADE_FRAMES,
)
from ui.board_renderer import draw_board
from ui.neon           import draw_glow_text


class GameScreen:
    def __init__(self, game):
        self.game = game

        # current_turn uses Board.PLAYER (1) and Board.AI (2) as the two slots
        self.current_turn = Board.PLAYER
        self._ai_timer    = 0
        self._ai_waiting  = False

        # Fade-in animation
        self._fade_cell  = None
        self._fade_alpha = 255
        self._fade_step  = 255 // FADE_FRAMES

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def on_enter(self):
        self.current_turn = Board.PLAYER
        self._ai_timer    = 0
        self._ai_waiting  = False
        self._fade_cell   = None
        self._fade_alpha  = 255

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _pixel_to_cell(self, px: int, py: int):
        col = (px - BOARD_OFFSET_X) // CELL_SIZE
        row = (py - BOARD_OFFSET_Y) // CELL_SIZE
        if 0 <= row < 3 and 0 <= col < 3:
            return row, col
        return None

    def _place(self, row: int, col: int, player: int) -> bool:
        if not self.game.board.make_move(row, col, player):
            return False
        self._fade_cell  = (row, col)
        self._fade_alpha = 0
        return True

    def _after_move(self):
        board = self.game.board
        if board.game_over:
            if board.winner == Board.PLAYER:
                self.game.scores[Board.PLAYER] += 1
            elif board.winner == Board.AI:
                self.game.scores[Board.AI] += 1
            else:
                self.game.scores["draw"] += 1
            self.game.change_state(GameState.RESULT)
            return

        # Switch turn between PLAYER and AI slots
        self.current_turn = (
            Board.AI if self.current_turn == Board.PLAYER else Board.PLAYER
        )

        # Only queue the AI in 1P mode when it's the AI's turn
        if self.game.mode == "1P" and self.current_turn == Board.AI:
            self._ai_timer   = 0
            self._ai_waiting = True

    # ── Event / Update / Draw ─────────────────────────────────────────────────

    def handle_events(self, events):
        board = self.game.board
        if board.game_over:
            return

        # In 1P mode, block human input while AI is "thinking"
        if self.game.mode == "1P" and self._ai_waiting:
            return

        # In 1P mode only PLAYER (P1) clicks are human
        # In 2P mode BOTH turns accept mouse clicks
        is_human_turn = (
            self.game.mode == "2P"
            or self.current_turn == Board.PLAYER
        )
        if not is_human_turn:
            return

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                cell = self._pixel_to_cell(*event.pos)
                if cell and self._place(*cell, self.current_turn):
                    self._after_move()

    def update(self, dt: int):
        # Fade animation
        if self._fade_alpha < 255:
            self._fade_alpha = min(255, self._fade_alpha + self._fade_step * 3)

        # AI move timer (1P only)
        if self._ai_waiting and not self.game.board.game_over:
            self._ai_timer += dt
            if self._ai_timer >= AI_DELAY_MS:
                self._ai_waiting = False
                result = self.game.board.ai_move()
                if result:
                    self._fade_cell  = result
                    self._fade_alpha = 0
                self._after_move()

    def draw(self, surface: pygame.Surface):
        W = SCREEN_WIDTH
        board = self.game.board

        self._draw_scoreboard(surface)
        self._draw_turn_indicator(surface, board)

        draw_board(
            surface, board,
            fade_cell=self._fade_cell,
            fade_alpha=self._fade_alpha,
        )

    def _draw_turn_indicator(self, surface, board):
        W = SCREEN_WIDTH
        if board.game_over:
            return

        if self.game.mode == "1P":
            if self._ai_waiting:
                text, color = "AI is thinking...", NEON_CYAN
            elif self.current_turn == Board.PLAYER:
                text, color = "Your Turn  [ X ]", NEON_PINK
            else:
                text, color = "AI's Turn  [ O ]", NEON_CYAN
        else:  # 2P
            if self.current_turn == Board.PLAYER:
                text, color = "Player 1's Turn  [ X ]", NEON_PINK
            else:
                text, color = "Player 2's Turn  [ O ]", NEON_CYAN

        surf = self.game.fonts["small"].render(text, True, color)
        # small background pill
        pill = pygame.Rect(W // 2 - surf.get_width() // 2 - 12,
                           108,
                           surf.get_width() + 24, 32)
        pygame.draw.rect(surface, DARK_PANEL, pill, border_radius=16)
        pygame.draw.rect(surface, color, pill, width=1, border_radius=16)
        surface.blit(surf, (pill.x + 12, pill.y + 4))

    def _draw_scoreboard(self, surface: pygame.Surface):
        W = SCREEN_WIDTH
        scores  = self.game.scores
        p1_wins = scores[Board.PLAYER]
        p2_wins = scores[Board.AI]
        draws   = scores["draw"]

        # Panel
        panel = pygame.Rect(30, 12, W - 60, 40)
        pygame.draw.rect(surface, DARK_PANEL, panel, border_radius=8)
        pygame.draw.rect(surface, PANEL_BORDER, panel, width=1, border_radius=8)

        # Coloured score segments
        if self.game.mode == "2P":
            p1_label = f"P1 X  {p1_wins}"
            p2_label = f"P2 O  {p2_wins}"
        else:
            p1_label = f"You X  {p1_wins}"
            p2_label = f"AI O  {p2_wins}"
        draw_label = f"Draws  {draws}"

        font = self.game.fonts["small"]
        p1_surf  = font.render(p1_label,  True, NEON_PINK)
        dr_surf  = font.render(draw_label, True, NEON_YELLOW)
        p2_surf  = font.render(p2_label,  True, NEON_CYAN)

        # Lay out evenly across the panel
        y = panel.y + (panel.height - p1_surf.get_height()) // 2
        surface.blit(p1_surf,  (panel.x + 18, y))
        surface.blit(dr_surf,  (panel.centerx - dr_surf.get_width() // 2, y))
        surface.blit(p2_surf,  (panel.right - p2_surf.get_width() - 18, y))
