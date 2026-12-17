# utils.py

# Utility file for the colors, window size and tuning numbers of the game

# In this file:
# - Running variable
# - Window size parameters
# - RGB colors
# - Player, alien, shield and timer numbers
# - File paths

# imports
#
import os

# Running variable
#
RUNNING = True

# Window size parameters
#
X = 600
Y = 700

# Frames per second
#
FPS = 60

# Colors
#
BLACK  = (  0,   0,   0)
WHITE  = (255, 255, 255)
GREEN  = (  0, 255,   0)
RED    = (255,   0,   0)
YELLOW = (255, 255,   0)
CYAN   = (  0, 255, 255)
PINK   = (255, 105, 180)
GRAY   = (120, 120, 120)

# Player numbers
#
PLAYER_WIDTH   = 40
PLAYER_HEIGHT  = 20
PLAYER_Y       = 620
GROUND_Y       = 650
PLAYER_SPEED   = 6
PLAYER_LIVES   = 3
BULLET_SPEED   = 11
BULLET_WIDTH   = 4
BULLET_HEIGHT  = 14

# Alien grid numbers (5 rows of 11)
#
ALIEN_ROWS     = 5
ALIEN_COLS     = 11
ALIEN_WIDTH    = 33
ALIEN_HEIGHT   = 24
ALIEN_PITCH_X  = 38
ALIEN_PITCH_Y  = 34
GRID_START_X   = 93
GRID_START_Y   = 110
GRID_MARGIN    = 20

# How far each new wave starts lower, and the most it can start lowered
#
WAVE_DROP      = 20
WAVE_DROP_MAX  = 120

# How far the formation drops each time it hits an edge
#
ALIEN_DROP     = 12

# Alien speed equation
# speed (pixels per second) = BASE + (aliens killed * INCREMENT)
# 55 aliens = 20 px/s, 1 alien = 20 + (54 * 3) = 182 px/s
#
ALIEN_BASE_SPEED  = 20
ALIEN_SPEED_STEP  = 3

# Points per alien row, row 0 is the top row
#
ROW_POINTS = [30, 20, 20, 10, 10]

# Alien bullets
#
ALIEN_BULLET_SPEED = 3
ALIEN_MAX_BULLETS  = 2
ALIEN_FIRE_MIN     = 900
ALIEN_FIRE_MAX     = 2200

# Shields
#
SHIELD_COUNT   = 4
SHIELD_BLOCK   = 6
SHIELD_Y       = 520

# Mystery ship
#
MYSTERY_Y         = 70
MYSTERY_WIDTH     = 44
MYSTERY_HEIGHT    = 20
MYSTERY_SPEED     = 2
MYSTERY_POINTS    = [50, 100, 150, 300]
MYSTERY_MIN_DELAY = 15000
MYSTERY_MAX_DELAY = 25000

# Timers in milliseconds
#
GAME_OVER_TIME = 5000
RESPAWN_TIME   = 2000
EXPLOSION_TIME = 800
WAVE_TIME      = 2000

# Boss, shows up every 5th wave
# Speed is pixels per second, the fire delay is ms
# Bonus is paid on the kill and drops every second of the fight
#
BOSS_EVERY       = 5
BOSS_HEALTH      = 20
BOSS_HEALTH_STEP = 5
BOSS_PIXEL       = 10
BOSS_Y           = 100
BOSS_SPEED       = 70
BOSS_SPEED_STEP  = 4
BOSS_FIRE_DELAY  = 1400
BOSS_BONUS       = 1000
BOSS_BONUS_DECAY = 20
BOSS_BONUS_MIN   = 300

# Stars in the background
#
STAR_COUNT = 90

# Score file
# Folder name matches the one already in the repo
#
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
SCORE_PATH = os.path.join(BASE_DIR, '..', 'assests', 'scores.txt')
FONT_PATH  = os.path.join(BASE_DIR, '..', 'assests', 'ARCADECLASSIC.TTF')
SOUND_DIR  = os.path.join(BASE_DIR, '..', 'assests', 'sounds')
TOP_N      = 5
NAME_LEN   = 3
#
# End of file
