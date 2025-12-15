import pygame

# --- Dimensions ---
ROWS = 6
COLUMNS = 7
SQUARESIZE = 100
RADIUS = int(SQUARESIZE / 2 - 8) 

WIDTH = COLUMNS * SQUARESIZE
HEIGHT = (ROWS + 1) * SQUARESIZE

# --- Modern Palette (Tailwind Style) ---
# الخلفية (Dark Slate)
BG_COLOR = (30, 41, 59) 

# البوردة (Royal Blue with Depth)
BOARD_COLOR = (37, 99, 235) 
BOARD_SHADOW = (29, 78, 216) 

# اللاعبين (Vibrant Red & Yellow)
RED_PIECE = (239, 68, 68)
RED_HIGHLIGHT = (252, 165, 165) 

YELLOW_PIECE = (234, 179, 8)
YELLOW_HIGHLIGHT = (253, 224, 71) 

# ألوان النصوص والأزرار
WHITE = (248, 250, 252)
BLACK = (15, 23, 42)
BUTTON_COLOR = (51, 65, 85)
BUTTON_HOVER = (71, 85, 105)

# --- Game Constants ---
PLAYER1 = 1
PLAYER2 = 2
EMPTY = 0

DIFFICULTY_LEVELS = {'Easy': 2, 'Medium': 4, 'Hard': 5}

# Sounds
SOUND_DROP = 'drop.wav'
SOUND_WIN = 'win.wav'
SOUND_HOVER = 'hover.wav'