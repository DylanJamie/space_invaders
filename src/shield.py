# shield.py

# Shield (bunker) class, made of small blocks that get chipped away

# In this file:
# - Building the bunker shape
# - Chipping blocks away when hit

# imports
#
import pygame
import utils

# Shape of one bunker, # is a block
#
SHAPE = [
    ".#########.",
    "###########",
    "###########",
    "###########",
    "###########",
    "###########",
    "####...####",
    "###.....###",
]

# Shield class
#
class Shield:

    # Initialize the bunker, x is the left side
    #
    def __init__(self, x):
        self.blocks = []
        size = utils.SHIELD_BLOCK

        # One small rect for every # in the shape
        #
        for ry, line in enumerate(SHAPE):
            for rx, char in enumerate(line):
                if char == "#":
                    self.blocks.append(pygame.Rect(x + rx * size, utils.SHIELD_Y + ry * size, size, size))

    # Chip the shield, returns True if the rect touched it
    #
    def hit(self, rect):

        # Did anything touch the bunker
        #
        touched = [b for b in self.blocks if rect.colliderect(b)]
        if not touched:
            return False

        # Remove the blocks touched plus a little around them so it looks chipped
        #
        area = rect.inflate(6, 6)
        self.blocks = [b for b in self.blocks if not area.colliderect(b)]
        return True

    # Draw every block that is left
    #
    def draw(self, screen):
        for block in self.blocks:
            pygame.draw.rect(screen, utils.GREEN, block)

# Build the four bunkers evenly across the screen
#
def build_shields():
    shields = []
    width   = len(SHAPE[0]) * utils.SHIELD_BLOCK
    gap     = utils.X // utils.SHIELD_COUNT
    for i in range(utils.SHIELD_COUNT):
        shields.append(Shield(gap * i + (gap - width) // 2))
    return shields
#
# End of file
