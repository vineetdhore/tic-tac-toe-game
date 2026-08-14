"""Unit tests for core/board.py — run with:  python -m pytest tests/"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from core.board import Board


def fresh() -> Board:
    return Board()


# ── Win detection ─────────────────────────────────────────────────────────────

def test_row_win():
    b = fresh()
    for col in range(3):
        b.make_move(0, col, Board.PLAYER)
    assert b.winner == Board.PLAYER
    assert b.game_over


def test_col_win():
    b = fresh()
    for row in range(3):
        b.make_move(row, 0, Board.AI)
    assert b.winner == Board.AI


def test_diag_win():
    b = fresh()
    for i in range(3):
        b.make_move(i, i, Board.PLAYER)
    assert b.winner == Board.PLAYER


def test_anti_diag_win():
    b = fresh()
    for i in range(3):
        b.make_move(i, 2 - i, Board.AI)
    assert b.winner == Board.AI


# ── Draw ──────────────────────────────────────────────────────────────────────

def test_draw():
    b = fresh()
    # X O X
    # X X O
    # O X O  — no winner, all cells filled
    moves = [
        (0,0,Board.PLAYER),(0,1,Board.AI),   (0,2,Board.PLAYER),
        (1,0,Board.PLAYER),(1,1,Board.PLAYER),(1,2,Board.AI),
        (2,0,Board.AI),   (2,1,Board.PLAYER),(2,2,Board.AI),
    ]
    for r, c, p in moves:
        b.make_move(r, c, p)
    assert b.winner is None
    assert b.game_over


# ── Invalid move rejection ────────────────────────────────────────────────────

def test_reject_occupied():
    b = fresh()
    assert b.make_move(1, 1, Board.PLAYER) is True
    assert b.make_move(1, 1, Board.AI) is False   # cell taken


def test_reject_after_game_over():
    b = fresh()
    for col in range(3):
        b.make_move(0, col, Board.PLAYER)
    assert b.game_over
    assert b.make_move(2, 2, Board.AI) is False


def test_reject_out_of_bounds():
    b = fresh()
    assert b.make_move(-1, 0, Board.PLAYER) is False
    assert b.make_move(0, 3, Board.PLAYER) is False


# ── AI move ───────────────────────────────────────────────────────────────────

def test_ai_returns_valid_cell():
    b = fresh()
    result = b.ai_move()
    assert result is not None
    row, col = result
    assert b.get(row, col) == Board.AI


def test_ai_returns_none_on_full_board():
    b = fresh()
    # Fill entire board with PLAYER to avoid triggering a win early
    moves = [(r, c) for r in range(3) for c in range(3)]
    # Alternate to avoid accidental win: fill in a draw pattern
    draw_order = [
        (0,0),(0,1),(0,2),
        (1,1),(1,0),(1,2),
        (2,1),(2,0),(2,2),
    ]
    players = [Board.PLAYER, Board.AI] * 5
    for (r,c), p in zip(draw_order, players):
        b.grid[r][c] = p   # bypass make_move to force-fill
    b.game_over = True
    assert b.ai_move() is None


# ── Reset ─────────────────────────────────────────────────────────────────────

def test_reset():
    b = fresh()
    b.make_move(0, 0, Board.PLAYER)
    b.make_move(0, 1, Board.PLAYER)
    b.make_move(0, 2, Board.PLAYER)
    assert b.game_over
    b.reset()
    assert not b.game_over
    assert b.winner is None
    assert b.win_line is None
    assert all(b.get(r, c) == Board.EMPTY for r in range(3) for c in range(3))
