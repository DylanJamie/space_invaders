# stars.py

# Simple star background

# In this file:
# - Random star positions
# - Twinkle and draw

# imports
#
import random
import pygame
import utils

# Stars class
#
class Stars:

    # Pick a random spot, size and brightness for every star once
    #
    def __init__(self):
        self.stars = []
        for _ in range(utils.STAR_COUNT):
            x      = random.randrange(utils.X)
            y      = random.randrange(utils.Y)
            size   = random.choice([1, 1, 1, 2])
            bright = random.randint(70, 170)
            self.stars.append((x, y, size, bright))

    # Draw the stars, a few get brighter for a moment so they twinkle
    #
    def draw(self, screen):
        tick = pygame.time.get_ticks() // 400
        for i, (x, y, size, bright) in enumerate(self.stars):
            if (i + tick) % 17 == 0:
                bright = 255
            screen.fill((bright, bright, bright), (x, y, size, size))
#
# End of file
