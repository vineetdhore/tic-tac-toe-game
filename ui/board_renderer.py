"""
Renders the 3x3 Tic-Tac-Toe board: grid lines, X / O symbols, win highlight.
"""

import pygame
from core.constants import (
    BOARD_OFFSET_X, BOARD_OFFSET_Y, BOARD_SIZE, CELL_SIZE,
    LINE_WIDTH, SYMBOL_PADDING,
    NEON_CYAN, NEON_PINK, COLOR_WIN, DIM_GREY, DARK_PANEL, GRID_COLOR,
)
from ui.neon import draw_glow_line, draw_glow_circle
from core.board import Board


# ── Grid ──────────────────────────────────────────────────────────────────────

def draw_grid(surface: pygame.Surface):
    """Draw the 3x3 neon grid lines."""
    ox, oy = BOARD_OFFSET_X, BOARD_OFFSET_Y

    # Board background
    board_rect = pygame.Rect(ox, oy, BOARD_SIZE, BOARD_SIZE)
    pygame.draw.rect(surface, DARK_PANEL, board_rect, border_radius=4)

    # Internal grid lines (2 vertical + 2 horizontal)
    for i in range(1, 3):
        # Vertical
        x = ox + i * CELL_SIZE
        draw_glow_line(surface, GRID_COLOR, (x, oy), (x, oy + BOARD_SIZE),
                       width=LINE_WIDTH, layers=3, max_spread=4)
        # Horizontal
        y = oy + i * CELL_SIZE
        draw_glow_line(surface, GRID_COLOR, (ox, y), (ox + BOARD_SIZE, y),
                       width=LINE_WIDTH, layers=3, max_spread=4)


# ── Symbols ───────────────────────────────────────────────────────────────────

def _cell_center(row: int, col: int) -> tuple[int, int]:
    cx = BOARD_OFFSET_X + col * CELL_SIZE + CELL_SIZE // 2
    cy = BOARD_OFFSET_Y + row * CELL_SIZE + CELL_SIZE // 2
    return cx, cy


def draw_x(surface: pygame.Surface, row: int, col: int, alpha: int = 255):
    """Draw a neon-pink X at board cell (row, col)."""
    cx, cy = _cell_center(row, col)
    half   = CELL_SIZE // 2 - SYMBOL_PADDING
    p1, p2 = (cx - half, cy - half), (cx + half, cy + half)
    p3, p4 = (cx + half, cy - half), (cx - half, cy + half)

    color = (*NEON_PINK[:3], alpha) if alpha < 255 else NEON_PINK

    # Use a temp surface so we can apply alpha fade
    tmp = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
    draw_glow_line(tmp, NEON_PINK, p1, p2, width=5, layers=4, max_spread=6)
    draw_glow_line(tmp, NEON_PINK, p3, p4, width=5, layers=4, max_spread=6)
    tmp.set_alpha(alpha)
    surface.blit(tmp, (0, 0))


def draw_o(surface: pygame.Surface, row: int, col: int, alpha: int = 255):
    """Draw a neon-cyan O at board cell (row, col)."""
    cx, cy = _cell_center(row, col)
    radius = CELL_SIZE // 2 - SYMBOL_PADDING

    tmp = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
    draw_glow_circle(tmp, NEON_CYAN, (cx, cy), radius, width=5, layers=4, max_spread=6)
    tmp.set_alpha(alpha)
    surface.blit(tmp, (0, 0))


# ── Win highlight ─────────────────────────────────────────────────────────────

def draw_win_line(surface: pygame.Surface, win_line: list[tuple[int, int]]):
    """Draw a glowing line through the three winning cells."""
    if not win_line or len(win_line) != 3:
        return
    start_center = _cell_center(*win_line[0])
    end_center   = _cell_center(*win_line[2])
    draw_glow_line(surface, COLOR_WIN, start_center, end_center,
                   width=6, layers=6, max_spread=12)


# ── Board snapshot ────────────────────────────────────────────────────────────

def draw_board(
    surface: pygame.Surface,
    board: Board,
    fade_cell: tuple[int, int] | None = None,
    fade_alpha: int = 255,
):
    """
    Draw grid + all placed symbols.

    fade_cell  : (row, col) of the most-recently-placed symbol (animates in)
    fade_alpha : 0-255, current alpha for the fading symbol
    """
    draw_grid(surface)

    for row in range(3):
        for col in range(3):
            val = board.get(row, col)
            if val == Board.EMPTY:
                continue

            is_fading = fade_cell == (row, col)
            alpha     = fade_alpha if is_fading else 255

            if val == Board.PLAYER:
                draw_x(surface, row, col, alpha)
            else:
                draw_o(surface, row, col, alpha)

    if board.win_line:
        draw_win_line(surface, board.win_line)
