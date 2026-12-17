# alien_grid.py

# Alien Grid class, the 5 x 11 formation of aliens

# In this file:
# - Alien count
# - Speed equation (fewer aliens = faster)
# - Block movement, edge drop and reverse
# - Which aliens have a clear path to shoot
# - Alien sprites

# imports
#
import random
import pygame
import utils

# Alien pictures, 11 x 8 pixels each, two frames per alien type
# Type 0 = top row, type 1 = middle rows, type 2 = bottom rows
#
SPRITES = [
    [
        [".....#.....", "....###....", "...#####...", "..##.#.##..",
         "..#######..", "....#.#....", "...#...#...", "....#.#...."],
        [".....#.....", "....###....", "...#####...", "..##.#.##..",
         "..#######..", "...#.#.#...", "..#.....#..", "...#...#..."],
    ],
    [
        ["..#.....#..", "...#...#...", "..#######..", ".##.###.##.",
         "###########", "#.#######.#", "#.#.....#.#", "...##.##..."],
        ["..#.....#..", "#..#...#..#", "#.#######.#", "###.###.###",
         "###########", ".#########.", "..#.....#..", ".#.......#."],
    ],
    [
        ["...#####...", ".#########.", "###########", "##..###..##",
         "###########", "...##.##...", "..##.#.##..", "##.......##"],
        ["...#####...", ".#########.", "###########", "##..###..##",
         "###########", "..###.###..", ".##.....##.", "..##...##.."],
    ],
]

# Which sprite type and color each row uses
#
ROW_TYPE  = [0, 1, 1, 2, 2]
ROW_COLOR = [utils.PINK, utils.CYAN, utils.CYAN, utils.GREEN, utils.GREEN]

# Turn the text picture into a surface once so drawing is fast
#
def build_sprite(rows, color):

    # Each picture pixel is 3 x 3 screen pixels
    #
    pixel = utils.ALIEN_WIDTH // len(rows[0])
    image = pygame.Surface((utils.ALIEN_WIDTH, utils.ALIEN_HEIGHT), pygame.SRCALPHA)

    # Fill in every # in the picture
    #
    for ry, line in enumerate(rows):
        for rx, char in enumerate(line):
            if char == "#":
                image.fill(color, (rx * pixel, ry * pixel, pixel, pixel))
    return image

# Alien Grid class
#
class AlienGrid:

    # Initialize the grid, wave 1 starts at the top, each wave starts lower
    #
    def __init__(self, wave=1):
        self.wave = wave

        # True means that alien is still alive
        #
        self.alive = [[True] * utils.ALIEN_COLS for _ in range(utils.ALIEN_ROWS)]

        # Amount of aliens, total at the start and how many are left
        #
        self.total       = utils.ALIEN_ROWS * utils.ALIEN_COLS
        self.alien_count = self.total

        # Position of the top left of the grid, each new wave starts lower
        #
        drop   = min((wave - 1) * utils.WAVE_DROP, utils.WAVE_DROP_MAX)
        self.x = float(utils.GRID_START_X)
        self.y = float(utils.GRID_START_Y + drop)

        # 1 = moving right, -1 = moving left
        #
        self.direction = 1
        self.speed     = self.get_speed()

        # Pre built sprites [row][frame]
        #
        self.images = []
        for row in range(utils.ALIEN_ROWS):
            frames = SPRITES[ROW_TYPE[row]]
            self.images.append([build_sprite(f, ROW_COLOR[row]) for f in frames])

    # Speed equation, the more aliens killed the faster the grid moves
    # speed = base + (killed * increment)
    #
    def get_speed(self):
        killed = self.total - self.alien_count
        return utils.ALIEN_BASE_SPEED + killed * utils.ALIEN_SPEED_STEP

    # Hitbox of one alien
    #
    def alien_rect(self, row, col):
        ax = int(self.x + col * utils.ALIEN_PITCH_X)
        ay = int(self.y + row * utils.ALIEN_PITCH_Y)
        return pygame.Rect(ax, ay, utils.ALIEN_WIDTH, utils.ALIEN_HEIGHT)

    # Hitboxes of every alien that is still alive
    #
    def alive_rects(self):
        rects = []
        for row in range(utils.ALIEN_ROWS):
            for col in range(utils.ALIEN_COLS):
                if self.alive[row][col]:
                    rects.append(self.alien_rect(row, col))
        return rects

    # Left and right edge of the aliens that are still alive
    #
    def get_bounds(self):
        cols = [c for c in range(utils.ALIEN_COLS)
                if any(self.alive[r][c] for r in range(utils.ALIEN_ROWS))]
        left  = self.x + min(cols) * utils.ALIEN_PITCH_X
        right = self.x + max(cols) * utils.ALIEN_PITCH_X + utils.ALIEN_WIDTH
        return left, right

    # Move the whole block, dt is the time since the last frame in ms
    #
    def update(self, dt):
        if self.alien_count == 0:
            return

        # Distance to move this frame
        #
        self.speed = self.get_speed()
        dx = self.direction * self.speed * dt / 1000.0
        left, right = self.get_bounds()

        # Hit the right edge: stop at the edge, drop down and reverse
        #
        if self.direction == 1 and right + dx >= utils.X - utils.GRID_MARGIN:
            self.x += (utils.X - utils.GRID_MARGIN) - right
            self.y += utils.ALIEN_DROP
            self.direction = -1

        # Hit the left edge: stop at the edge, drop down and reverse
        #
        elif self.direction == -1 and left + dx <= utils.GRID_MARGIN:
            self.x += utils.GRID_MARGIN - left
            self.y += utils.ALIEN_DROP
            self.direction = 1

        # Otherwise just keep moving
        #
        else:
            self.x += dx

    # Check a bullet against the aliens, returns the points (0 if nothing hit)
    #
    def hit(self, bullet):
        for row in range(utils.ALIEN_ROWS):
            for col in range(utils.ALIEN_COLS):
                if self.alive[row][col] and bullet.colliderect(self.alien_rect(row, col)):
                    self.alive[row][col] = False
                    self.alien_count -= 1
                    return utils.ROW_POINTS[row]
        return 0

    # Pick a random alien that has a clear path below it and return its bullet
    # Only the lowest alive alien in each column can shoot
    #
    def shoot(self):
        shooters = []
        for col in range(utils.ALIEN_COLS):
            for row in range(utils.ALIEN_ROWS - 1, -1, -1):
                if self.alive[row][col]:
                    shooters.append(self.alien_rect(row, col))
                    break

        # No aliens left, nobody to shoot
        #
        if not shooters:
            return None

        rect = random.choice(shooters)
        return pygame.Rect(rect.centerx - 2, rect.bottom, 4, 14)

    # Bottom of the lowest alien alive, used for the aliens reached the bottom check
    #
    def lowest_bottom(self):
        rects = self.alive_rects()
        if not rects:
            return 0
        return max(r.bottom for r in rects)

    # Draw every alien, the legs swap frames as the grid moves
    #
    def draw(self, screen):
        frame = int(self.x // 10) % 2
        for row in range(utils.ALIEN_ROWS):
            for col in range(utils.ALIEN_COLS):
                if self.alive[row][col]:
                    rect = self.alien_rect(row, col)
                    screen.blit(self.images[row][frame], rect)
#
# End of file
