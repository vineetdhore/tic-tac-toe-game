"""
Neon glow helpers.

All drawing is done on the *surface* you pass in, using layered semi-transparent
shapes to simulate a bloom / glow effect without any external libraries.
"""

import pygame
from core.constants import DARK_BG


def _alpha_surface(width: int, height: int) -> pygame.Surface:
    """Return a per-pixel-alpha surface of the given size."""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    return surf


def draw_glow_rect(
    surface: pygame.Surface,
    color: tuple,
    rect: pygame.Rect,
    border_radius: int = 8,
    layers: int = 6,
    max_spread: int = 12,
):
    """Draw a rounded-rectangle with a layered glow halo around it."""
    r, g, b = color[:3]
    for i in range(layers, 0, -1):
        spread  = int(max_spread * (i / layers))
        alpha   = int(60 * (i / layers))
        glow_rect = rect.inflate(spread * 2, spread * 2)
        glow_surf = _alpha_surface(glow_rect.width, glow_rect.height)
        pygame.draw.rect(
            glow_surf,
            (r, g, b, alpha),
            glow_surf.get_rect(),
            border_radius=border_radius + spread,
        )
        surface.blit(glow_surf, glow_rect.topleft)

    # Solid core
    pygame.draw.rect(surface, color, rect, border_radius=border_radius)


def draw_glow_line(
    surface: pygame.Surface,
    color: tuple,
    start: tuple,
    end: tuple,
    width: int = 3,
    layers: int = 5,
    max_spread: int = 8,
):
    """Draw a line with a layered glow halo."""
    r, g, b = color[:3]
    for i in range(layers, 0, -1):
        spread = int(max_spread * (i / layers))
        alpha  = int(80 * (i / layers))
        # Draw onto a temp surface matching the whole screen
        tmp = _alpha_surface(surface.get_width(), surface.get_height())
        pygame.draw.line(tmp, (r, g, b, alpha), start, end, width + spread * 2)
        surface.blit(tmp, (0, 0))

    # Solid core line
    pygame.draw.line(surface, color, start, end, width)


def draw_glow_circle(
    surface: pygame.Surface,
    color: tuple,
    center: tuple,
    radius: int,
    width: int = 3,
    layers: int = 5,
    max_spread: int = 8,
):
    """Draw a circle (ring) with a layered glow halo."""
    r, g, b = color[:3]
    cx, cy = center
    for i in range(layers, 0, -1):
        spread = int(max_spread * (i / layers))
        alpha  = int(80 * (i / layers))
        tmp = _alpha_surface(surface.get_width(), surface.get_height())
        pygame.draw.circle(tmp, (r, g, b, alpha), center, radius + spread, width + spread * 2)
        surface.blit(tmp, (0, 0))

    # Solid core ring
    pygame.draw.circle(surface, color, center, radius, width)


def draw_glow_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: tuple,
    center: tuple,
    layers: int = 4,
    max_spread: int = 6,
):
    """
    Render text with a clean glow halo centred at *center*.

    Strategy: render the glow offsets onto a single dedicated SRCALPHA
    canvas (so they blend together correctly), then blit the sharp
    foreground text on top.  This prevents the muddy/distorted look that
    occurs when many semi-transparent copies of the text are stacked
    directly on the destination surface.
    """
    r, g, b = color[:3]

    # Render the sharp text once to measure size
    sharp = font.render(text, True, color)
    tw, th = sharp.get_size()

    # Canvas is large enough to hold the text + max spread on all sides
    pad    = max_spread + 2
    cw, ch = tw + pad * 2, th + pad * 2

    # --- Glow canvas ---
    glow_canvas = pygame.Surface((cw, ch), pygame.SRCALPHA)
    glow_canvas.fill((0, 0, 0, 0))

    for i in range(1, layers + 1):
        spread = int(max_spread * (i / layers))
        # Alpha decreases as spread increases (outer rings are dimmer)
        alpha  = int(90 * (1 - i / (layers + 1)))
        glow_surf = font.render(text, True, (r, g, b))
        glow_surf.set_alpha(max(0, alpha))
        # Blit at each of the 8 cardinal + diagonal offsets
        for dx in (-spread, 0, spread):
            for dy in (-spread, 0, spread):
                if dx == 0 and dy == 0:
                    continue
                glow_canvas.blit(glow_surf, (pad + dx, pad + dy))

    # Blit sharp text on top of glow canvas (no offset)
    glow_canvas.blit(sharp, (pad, pad))

    # Blit the finished canvas centred at *center*
    cx = center[0] - cw // 2
    cy = center[1] - ch // 2
    surface.blit(glow_canvas, (cx, cy))
