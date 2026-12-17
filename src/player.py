# player.py

# Player (SpaceShip) class, controls, shooting, score and lives

# In this file:
# - Left and right movement
# - One bullet at a time shooting
# - Score math
# - Lives tracking (drawn by the Game class)

# imports
#
import pygame
import utils

# Player class
#
class Player:

    # Initialize the player
    #
    def __init__(self):

        # Size and position of the ship
        #
        self.width  = utils.PLAYER_WIDTH
        self.height = utils.PLAYER_HEIGHT
        self.x      = (utils.X - self.width) // 2
        self.y      = utils.PLAYER_Y

        # Speed of the ship in pixels per frame
        #
        self.speed = utils.PLAYER_SPEED

        # Score and lives
        #
        self.score = 0
        self.lives = utils.PLAYER_LIVES

        # The one bullet, None means we are free to shoot
        #
        self.bullet = None

        # False while the ship is destroyed and waiting to respawn
        #
        self.alive = True

    # Hitbox of the ship
    #
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    # Fire controls, only fires if no bullet is already in the air
    #
    def player_controls(self, event):
        if event.type == pygame.KEYDOWN and self.alive:
            if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                self.shoot()

    # Create the bullet at the top of the ship
    #
    def shoot(self):

        # Cannot fire again until the last bullet hit something or left the screen
        #
        if self.bullet is None:
            bx = self.x + (self.width - utils.BULLET_WIDTH) // 2
            by = self.y - utils.BULLET_HEIGHT
            self.bullet = pygame.Rect(bx, by, utils.BULLET_WIDTH, utils.BULLET_HEIGHT)

    # Move left and right while the key is held
    #
    def move(self):
        if not self.alive:
            return

        # Read which keys are held right now
        #
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed

        # Keep the ship inside the window
        #
        self.x = max(0, min(utils.X - self.width, self.x))

    # Move the bullet up, free it once it leaves the screen
    #
    def update_bullet(self):
        if self.bullet is not None:
            self.bullet.y -= utils.BULLET_SPEED
            if self.bullet.bottom < 0:
                self.bullet = None

    # Called by Game when the bullet hits something so we can shoot again
    #
    def bullet_hit(self):
        self.bullet = None

    # Score math, current score plus the points of the killed alien
    #
    def add_score(self, points):
        self.score = self.score + points

    # Lose a life, the ship is destroyed and the bullet is gone
    #
    def lose_life(self):
        self.lives -= 1
        self.alive  = False
        self.bullet = None

    # Put the ship back in the middle after a respawn
    #
    def respawn(self):
        self.x     = (utils.X - self.width) // 2
        self.alive = True

    # Draw the ship and its bullet
    #
    def draw(self, screen):
        if self.alive:

            # Body and turret
            #
            pygame.draw.rect(screen, utils.GREEN, (self.x, self.y + 8, self.width, self.height - 8))
            pygame.draw.rect(screen, utils.GREEN, (self.x + 6, self.y + 3, self.width - 12, 6))
            pygame.draw.rect(screen, utils.GREEN, (self.x + self.width // 2 - 2, self.y - 2, 4, 6))

        # Bullet
        #
        if self.bullet is not None:
            pygame.draw.rect(screen, utils.WHITE, self.bullet)
#
# End of file
