# boss.py

# Boss class, one big alien that takes the place of the rows every 5th wave

# In this file:
# - Boss health
# - Side to side movement (faster as it gets hurt)
# - Three bullet volley
# - Kill bonus that shrinks the longer the fight takes
# - Boss picture and health bar

# imports
#
import random
import pygame
import utils

# Boss picture, 11 x 8 pixels, # is a filled pixel
#
BOSS_SPRITE = [
    "..#.....#..",
    "...#...#...",
    "..#######..",
    ".##.###.##.",
    "###########",
    "###########",
    "#.#.....#.#",
    "##.##.##.##",
]

# Turn the picture into a surface in one color
#
def build_boss_image(color):
    pixel = utils.BOSS_PIXEL
    size  = (len(BOSS_SPRITE[0]) * pixel, len(BOSS_SPRITE) * pixel)
    image = pygame.Surface(size, pygame.SRCALPHA)

    # Fill in every # in the picture
    #
    for ry, line in enumerate(BOSS_SPRITE):
        for rx, char in enumerate(line):
            if char == "#":
                image.fill(color, (rx * pixel, ry * pixel, pixel, pixel))
    return image

# Boss class
#
class Boss:

    # Initialize the boss, number is 1 for wave 5, 2 for wave 10 and so on
    #
    def __init__(self, number):

        # Every new boss takes a few more hits
        #
        self.max_health = utils.BOSS_HEALTH + (number - 1) * utils.BOSS_HEALTH_STEP
        self.health     = self.max_health

        # Normal picture and a white one for the flash when hit
        #
        self.image       = build_boss_image(utils.RED)
        self.flash_image = build_boss_image(utils.WHITE)
        self.flash_timer = 0

        # Start in the middle moving right
        #
        self.x         = float((utils.X - self.image.get_width()) // 2)
        self.y         = utils.BOSS_Y
        self.direction = 1

        # Time until the next volley and how long the fight has lasted
        #
        self.fire_timer = utils.BOSS_FIRE_DELAY
        self.fight_time = 0

    # Hitbox of the boss
    #
    def get_rect(self):
        return pygame.Rect(int(self.x), self.y, self.image.get_width(), self.image.get_height())

    # True once every hit point is gone
    #
    def is_dead(self):
        return self.health <= 0

    # Bonus for the kill, loses points for every second of the fight
    #
    def bonus(self):
        lost = (self.fight_time // 1000) * utils.BOSS_BONUS_DECAY
        return max(utils.BOSS_BONUS_MIN, utils.BOSS_BONUS - lost)

    # Move side to side, dt is the time since the last frame in ms
    #
    def update(self, dt):
        self.fight_time  += dt
        self.flash_timer -= dt

        # The more hurt the boss is the faster it moves
        #
        speed   = utils.BOSS_SPEED + (self.max_health - self.health) * utils.BOSS_SPEED_STEP
        self.x += self.direction * speed * dt / 1000.0

        # Bounce off the edges
        #
        right = utils.X - utils.GRID_MARGIN - self.image.get_width()
        if self.x >= right:
            self.x = right
            self.direction = -1
        elif self.x <= utils.GRID_MARGIN:
            self.x = utils.GRID_MARGIN
            self.direction = 1

    # Count down and return a list of new bullets (empty most of the time)
    #
    def shoot(self, dt):
        self.fire_timer -= dt
        if self.fire_timer > 0:
            return []

        # Random wait before the next volley
        #
        self.fire_timer = utils.BOSS_FIRE_DELAY + random.randint(0, 600)

        # One bullet from the left, middle and right of the boss
        #
        rect = self.get_rect()
        return [pygame.Rect(x - 2, rect.bottom, 4, 14)
                for x in (rect.left + 8, rect.centerx, rect.right - 8)]

    # Check the player bullet, True if the boss was hit
    #
    def hit(self, bullet):
        if self.is_dead() or not bullet.colliderect(self.get_rect()):
            return False
        self.health     -= 1
        self.flash_timer = 100
        return True

    # Draw the boss and its health bar
    #
    def draw(self, screen):
        if self.is_dead():
            return

        # White for a moment after a hit
        #
        image = self.flash_image if self.flash_timer > 0 else self.image
        screen.blit(image, self.get_rect())

        # Health bar, red background with green for what is left
        #
        width = 200
        left  = (utils.X - width) // 2
        pygame.draw.rect(screen, utils.RED,   (left, 60, width, 10))
        pygame.draw.rect(screen, utils.GREEN, (left, 60, width * self.health // self.max_health, 10))
#
# End of file
