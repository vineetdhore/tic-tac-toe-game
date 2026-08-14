import random


class Board:
    """3x3 Tic-Tac-Toe board with game logic and a Minimax AI."""

    EMPTY  = 0
    PLAYER = 1   # human / player-1
    AI     = 2   # AI    / player-2

    WIN_LINES = [
        # rows
        [(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)],
        # cols
        [(0, 0), (1, 0), (2, 0)],
        [(0, 1), (1, 1), (2, 1)],
        [(0, 2), (1, 2), (2, 2)],
        # diagonals
        [(0, 0), (1, 1), (2, 2)],
        [(0, 2), (1, 1), (2, 0)],
    ]

    def __init__(self):
        self.reset()

    # ── State ─────────────────────────────────────────────────────────────────

    def reset(self):
        """Clear the board and reset state."""
        self.grid      = [[self.EMPTY] * 3 for _ in range(3)]
        self.winner    = None   # PLAYER | AI | None
        self.win_line  = None   # list of (row, col) triples
        self.game_over = False

    # ── Queries ───────────────────────────────────────────────────────────────

    def get(self, row: int, col: int) -> int:
        return self.grid[row][col]

    def is_valid_move(self, row: int, col: int) -> bool:
        return (
            0 <= row < 3
            and 0 <= col < 3
            and self.grid[row][col] == self.EMPTY
            and not self.game_over
        )

    def empty_cells(self) -> list[tuple[int, int]]:
        return [
            (r, c)
            for r in range(3)
            for c in range(3)
            if self.grid[r][c] == self.EMPTY
        ]

    def check_winner(self) -> int | None:
        """Return winning player value (PLAYER or AI) or None."""
        for line in self.WIN_LINES:
            values = [self.grid[r][c] for (r, c) in line]
            if values[0] != self.EMPTY and values[0] == values[1] == values[2]:
                return values[0]
        return None

    def is_draw(self) -> bool:
        return not self.empty_cells() and self.check_winner() is None

    # ── Mutations ─────────────────────────────────────────────────────────────

    def make_move(self, row: int, col: int, player: int) -> bool:
        """
        Place *player* at (row, col).
        Returns True if the move was accepted, False otherwise.
        Also updates winner / win_line / game_over.
        """
        if not self.is_valid_move(row, col):
            return False

        self.grid[row][col] = player

        # Check outcome
        winner = self.check_winner()
        if winner is not None:
            self.winner   = winner
            # find the winning line for highlighting
            for line in self.WIN_LINES:
                vals = [self.grid[r][c] for (r, c) in line]
                if vals[0] == winner and vals[0] == vals[1] == vals[2]:
                    self.win_line = line
                    break
            self.game_over = True
        elif self.is_draw():
            self.game_over = True

        return True

    def ai_move(self) -> tuple[int, int] | None:
        """
        Pick the best move using Minimax with alpha-beta pruning.
        Returns (row, col) or None if the board is full.
        """
        cells = self.empty_cells()
        if not cells:
            return None

        # On the very first move (board empty) just pick a random cell —
        # all first moves are equivalent for minimax and this avoids any
        # perception of the AI always going centre.
        if len(cells) == 9:
            row, col = random.choice(cells)
            self.make_move(row, col, self.AI)
            return row, col

        best_score = -1000
        best_move  = cells[0]

        for (r, c) in cells:
            self.grid[r][c] = self.AI
            score = self._minimax(False, -1000, 1000)
            self.grid[r][c] = self.EMPTY
            if score > best_score:
                best_score = score
                best_move  = (r, c)

        row, col = best_move
        self.make_move(row, col, self.AI)
        return row, col

    # ── Minimax ───────────────────────────────────────────────────────────────

    def _score(self) -> int | None:
        """Return +10 (AI wins), -10 (PLAYER wins), 0 (draw), or None (ongoing)."""
        winner = self.check_winner()
        if winner == self.AI:
            return 10
        if winner == self.PLAYER:
            return -10
        if self.is_draw():
            return 0
        return None

    def _minimax(self, is_maximising: bool, alpha: int, beta: int) -> int:
        score = self._score()
        if score is not None:
            return score

        if is_maximising:
            best = -1000
            for (r, c) in self.empty_cells():
                self.grid[r][c] = self.AI
                best = max(best, self._minimax(False, alpha, beta))
                self.grid[r][c] = self.EMPTY
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
            return best
        else:
            best = 1000
            for (r, c) in self.empty_cells():
                self.grid[r][c] = self.PLAYER
                best = min(best, self._minimax(True, alpha, beta))
                self.grid[r][c] = self.EMPTY
                beta = min(beta, best)
                if beta <= alpha:
                    break
            return best
