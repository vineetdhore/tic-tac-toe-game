# ─── Screen ───────────────────────────────────────────────────────────────────
SCREEN_WIDTH  = 600
SCREEN_HEIGHT = 700
FPS           = 60

# ─── Colour palette — deep space neon ─────────────────────────────────────────
DARK_BG        = (8,   8,   20)       # near-black navy
DARK_PANEL     = (16,  16,  38)       # slightly lighter panel
PANEL_BORDER   = (45,  45,  90)       # subtle panel outline

# Neon accents
NEON_CYAN      = (0,   230, 255)      # electric blue-cyan  (O symbol / P2)
NEON_PINK      = (255, 50,  160)      # hot magenta-pink    (X symbol / P1)
NEON_PURPLE    = (160, 0,   255)      # deep violet
NEON_GREEN     = (0,   255, 140)      # mint green          (win / you win)
NEON_YELLOW    = (255, 220, 0)        # golden yellow       (draw / win line)
NEON_ORANGE    = (255, 130, 0)        # vivid orange        (AI wins)

WHITE          = (255, 255, 255)
LIGHT_GREY     = (190, 190, 215)
DIM_GREY       = (80,  80,  110)
MUTED_BLUE     = (100, 110, 160)      # footer / captions

# Player colours (referenced by board renderer)
COLOR_X        = NEON_PINK
COLOR_O        = NEON_CYAN
COLOR_WIN      = NEON_YELLOW

# Grid colour
GRID_COLOR     = (50,  55,  100)

# ─── Board geometry ───────────────────────────────────────────────────────────
BOARD_OFFSET_X = 50          # left margin
BOARD_OFFSET_Y = 155         # top margin (space for scoreboard + turn label)
BOARD_SIZE     = 500         # total board width/height
CELL_SIZE      = BOARD_SIZE // 3   # 166 px per cell
LINE_WIDTH     = 4
SYMBOL_PADDING = 28          # gap between cell edge and symbol

# ─── Timing ───────────────────────────────────────────────────────────────────
AI_DELAY_MS    = 500         # milliseconds before AI makes its move
FADE_FRAMES    = 10          # frames for symbol fade-in
