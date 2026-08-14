# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A desktop Tic-Tac-Toe game built with Pygame, featuring a "neon" glow visual theme, 1-player (vs. Minimax AI) and 2-player local modes.

## Commands

Setup:
```
pip install -r requirements.txt
```

Run the game:
```
python main.py
```

Run tests:
```
python -m pytest tests/
```

Run a single test:
```
python -m pytest tests/test_board.py::test_row_win
```

There is no linter or build step configured in this repo.

## Architecture

### State machine / screen routing

`Game` (`game.py`) owns the Pygame window, clock, font cache, session scores, and the shared `Board` instance. It holds `self.state: GameState` (`core/game_state.py`) and a `self.screens: dict[GameState, ScreenHandler]` mapping each state to a screen-handler instance built once at startup. The main loop (`Game.run`) each frame: polls events, dispatches `handle_events` / `update` / `draw` to `self.screens[self.state]`, then flips the display.

Every screen handler (`screens/*.py`) implements the same informal interface:
- `__init__(self, game)` — builds its `Button`s and any static layout, stores a reference to `game`
- `on_enter(self)` — called by `Game.change_state()` whenever the state becomes active; used to reset per-visit state (e.g. `GameScreen` resets whose turn it is)
- `handle_events(self, events)` — processes the frame's Pygame events
- `update(self, dt)` — advances animations/timers (`dt` is milliseconds since last frame)
- `draw(self, surface)` — renders to the given surface

State transitions happen by calling `self.game.change_state(GameState.X)` from within a screen's `handle_events`. There is no other routing mechanism — to add a new screen, add a `GameState` member, build a handler with this interface, and register it in `Game.screens`.

### Core game logic (`core/`)

`core/board.py` (`Board`) is the only place game rules live — pure logic, no Pygame dependency, hence directly unit-testable. It tracks a 3x3 `grid` using `Board.EMPTY` / `Board.PLAYER` / `Board.AI` (`PLAYER` = P1/X in both 1P and 2P modes; in 2P mode, "AI" is reused as the P2/O slot even though no AI runs). `make_move` mutates the grid and updates `winner` / `win_line` / `game_over`. `ai_move` implements minimax with alpha-beta pruning (`_minimax`, `_score`); the very first AI move is randomized rather than computed, since all opening moves are minimax-equivalent.

`core/constants.py` centralizes screen size, the neon color palette, board geometry (offsets/cell size derived from `BOARD_SIZE // 3`), and timing constants (`AI_DELAY_MS`, `FADE_FRAMES`). Screens and UI code should pull layout/color values from here rather than hardcoding them.

`core/game_state.py` is just the `GameState` enum used as the state-machine key.

### UI/rendering layer (`ui/`)

`ui/neon.py` provides the low-level glow-drawing primitives (`draw_glow_rect`, `draw_glow_line`, `draw_glow_circle`, `draw_glow_text`) — all glow effects are hand-rolled by stacking semi-transparent shapes on `SRCALPHA` surfaces (no external shader/lighting library). Every other visual component builds on these.

`ui/button.py` (`Button`) is the shared clickable-button widget used by every screen; construct with a `pygame.Rect`, base/hover colors, and a font from `game.fonts`.

`ui/board_renderer.py` draws the 3x3 grid, X/O symbols, and the winning-line highlight given a `Board` instance; it also handles the newest-symbol fade-in animation via `fade_cell`/`fade_alpha`, which `GameScreen` drives frame-by-frame.

### Fonts

`Game.__init__` builds a single font cache (`self.fonts`) using `pygame.font.SysFont("segoeui", ...)` at fixed sizes (`title`, `large`, `medium`, `small`, `tiny`) — no font files are bundled (`assets/fonts` exists but is unused by the current code). Screens read fonts from `game.fonts[...]` rather than creating their own.

## Testing notes

`tests/test_board.py` covers `Board` only (wins on rows/cols/diagonals, draws, invalid-move rejection, AI move validity, reset) since it's the sole logic module without a Pygame dependency. It manually inserts the repo root onto `sys.path` — run pytest from the repo root (`python -m pytest tests/`) rather than `cd`-ing into `tests/`.
