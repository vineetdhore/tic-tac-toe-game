"""
Reusable neon Button component.
"""

import pygame
from ui.neon import draw_glow_rect
from core.constants import WHITE, DIM_GREY, DARK_PANEL


class Button:
    """
    A rectangular button with neon glow on hover.

    Parameters
    ----------
    text       : label string
    rect       : pygame.Rect  (position & size)
    color      : normal border / glow colour  (RGB)
    hover_color: border / glow colour when hovered (RGB)
    font       : pygame.font.Font
    text_color : colour of the label (default WHITE)
    """

    def __init__(
        self,
        text: str,
        rect: pygame.Rect,
        color: tuple,
        hover_color: tuple,
        font: pygame.font.Font,
        text_color: tuple = WHITE,
    ):
        self.text        = text
        self.rect        = pygame.Rect(rect)
        self.color       = color
        self.hover_color = hover_color
        self.font        = font
        self.text_color  = text_color
        self._hovered    = False

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, mouse_pos: tuple):
        """Call every frame with current mouse position to track hover state."""
        self._hovered = self.rect.collidepoint(mouse_pos)

    # ── Draw ──────────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface):
        active_color = self.hover_color if self._hovered else self.color

        # Background fill
        pygame.draw.rect(surface, DARK_PANEL, self.rect, border_radius=8)

        # Glow border
        draw_glow_rect(
            surface,
            active_color,
            self.rect,
            border_radius=8,
            layers=4 if self._hovered else 2,
            max_spread=10 if self._hovered else 5,
        )

        # Outline only on top (covers the filled rect outline)
        pygame.draw.rect(surface, active_color, self.rect, width=2, border_radius=8)

        # Label
        label = self.font.render(self.text, True, self.text_color)
        lx = self.rect.centerx - label.get_width() // 2
        ly = self.rect.centery - label.get_height() // 2
        surface.blit(label, (lx, ly))

    # ── Event ─────────────────────────────────────────────────────────────────

    def is_clicked(self, event: pygame.event.Event) -> bool:
        """Return True if *event* is a left-click inside this button."""
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )
