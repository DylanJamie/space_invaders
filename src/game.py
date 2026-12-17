# game.py

# Game which controls the loop that runs Space Invaders

# In this file:
# - pygame inits
# - Game states (waiting, playing, game over, name entry, scoreboard)
# - Collisions between bullets, aliens, boss, shields, mystery ship and the player
# - Boss wave every 5th wave
# - Sounds and star background
# - HUD drawing
# - Game over timer, ship explosion and respawn delay

# imports
#
import random
import pygame
import utils
import scores
from player import Player
from alien_grid import AlienGrid
from shield import build_shields
from boss import Boss
from stars import Stars
from sounds import Sounds

# Game class
#
class Game:

    # Initialize the game
    #
    def __init__(self):
        self.screen = None
        self.clock  = None

        # Fonts are made in start_game after pygame is initialized
        #
        self.font_big   = None
        self.font_med   = None
        self.font_small = None

        # Sounds are loaded in start_game, the stars can be made right away
        #
        self.sounds = None
        self.stars  = Stars()

        # Name the player types in at the end
        #
        self.name = ""

        # Set up the very first game
        #
        self.new_game()

    # Reset everything for a brand new game
    #
    def new_game(self):
        self.player = Player()
        self.wave   = 4
        self.name   = ""
        self.start_wave()

    # Set up a wave, every 5th wave is a boss, otherwise the alien grid
    #
    def start_wave(self):
        if self.wave % utils.BOSS_EVERY == 0:
            self.grid = None
            self.boss = Boss(self.wave // utils.BOSS_EVERY)
            banner    = "BOSS WAVE"
        else:
            self.grid = AlienGrid(self.wave)
            self.boss = None
            banner    = "WAVE " + str(self.wave)

        # Line under the banner, only used after a boss kill
        #
        self.bonus_text = ""
        self.shields       = build_shields()
        self.alien_bullets = []
        self.mystery       = None
        self.player.bullet = None

        # Timers in ms until the next alien shot and the next mystery ship
        #
        self.fire_timer    = random.randint(utils.ALIEN_FIRE_MIN, utils.ALIEN_FIRE_MAX)
        self.mystery_timer = random.randint(utils.MYSTERY_MIN_DELAY, utils.MYSTERY_MAX_DELAY)

        # Short pause that shows the wave number
        #
        self.set_wait(banner, utils.WAVE_TIME)

    # Freeze the game for a number of ms while a message shows
    #
    def set_wait(self, text, ms):
        self.state      = 'waiting'
        self.wait_text  = text
        self.wait_timer = ms

    # Start game and initialize the window
    #
    def start_game(self):

        # initialize pygame, a small audio buffer keeps the sounds from lagging
        #
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        self.sounds = Sounds()

        # Draw the window for the game
        #
        self.screen = pygame.display.set_mode((utils.X, utils.Y))
        self.clock  = pygame.time.Clock()
        pygame.display.set_caption("Space Invaders")

        # Load the fonts
        #
        self.font_big   = pygame.font.Font(utils.FONT_PATH, 56)
        self.font_med   = pygame.font.Font(utils.FONT_PATH, 30)
        self.font_small = pygame.font.Font(utils.FONT_PATH, 22)

    # Quit pygame, called by main after the loop ends
    #
    def quit_game(self):
        pygame.quit()

    # Handle the window close button and key presses
    #
    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                utils.RUNNING = False

            # Player controls, only while playing
            #
            if self.state == 'playing':
                if self.player.player_controls(event):
                    self.sounds.play("player_shot")

            # Typing the 3 character name
            #
            if self.state == 'name_entry' and event.type == pygame.KEYDOWN:
                self.name_input(event)

            # Scoreboard choices, Enter = play again, Escape = quit
            #
            if self.state == 'scoreboard' and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.new_game()
                elif event.key == pygame.K_ESCAPE:
                    utils.RUNNING = False

    # Typing in the name, letters and numbers only
    #
    def name_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]

        # Enter saves the score once there are 3 characters
        #
        elif event.key == pygame.K_RETURN:
            if len(self.name) == utils.NAME_LEN:
                scores.save_score(utils.SCORE_PATH, self.name, self.player.score)
                self.state = 'scoreboard'

        # Add the character
        #
        else:
            char = event.unicode.upper()
            if len(char) == 1 and char.isascii() and char.isalnum() and len(self.name) < utils.NAME_LEN:
                self.name += char

    # The game is over, show GAME OVER for about 5 seconds
    #
    def end_game(self):
        self.state       = 'game_over'
        self.over_timer  = utils.GAME_OVER_TIME
        self.player.alive = False

    # Update the game and draw everything, called every loop
    #
    def update_screen(self):

        # Time since the last frame in ms, capped so a lag spike does not teleport things
        #
        dt = min(self.clock.tick(utils.FPS), 50)

        # Update depending on the state
        #
        if self.state == 'playing':
            self.update_playing(dt)

        # Waiting: wave start or respawn delay
        #
        elif self.state == 'waiting':
            self.wait_timer -= dt
            if self.wait_timer <= 0:
                self.player.respawn()
                self.state = 'playing'

        # Game over timer then go to the name entry screen
        #
        elif self.state == 'game_over':
            self.over_timer -= dt
            if self.over_timer <= 0:
                self.name  = ""
                self.state = 'name_entry'

        # The explosion keeps moving even while the game is frozen
        #
        self.player.update_explosion(dt)

        # The ufo sound only plays while the mystery ship is flying
        #
        self.sounds.set_ufo(self.state == 'playing' and self.mystery is not None)

        # Draw
        #
        self.draw()
        pygame.display.flip()

    # Everything that happens while playing
    #
    def update_playing(self, dt):

        # Player ship and bullet
        #
        self.player.move()
        self.player.update_bullet()

        # Alien block or boss movement
        #
        if self.boss is None:
            self.grid.update(dt)
        else:
            self.boss.update(dt)

        # Aliens, mystery ship and shooting
        #
        self.check_player_bullet()
        # No mystery ship during a boss fight
        #
        if self.boss is None:
            self.update_mystery(dt)
        self.update_alien_fire(dt)
        self.update_alien_bullets()

        # Boss waves have their own ending
        #
        if self.boss is not None:
            self.check_boss_dead()
            return

        # Aliens walking into a shield eat it
        #
        for rect in self.grid.alive_rects():
            for shield in self.shields:
                shield.hit(rect)

        # The lowest alien that is still alive reached the ground, game over no matter how many lives are left
        # Dead aliens are skipped so an empty row never counts
        #
        if self.grid.lowest_bottom() >= utils.GROUND_Y:
            self.player.explode()
            self.sounds.play("explosion")
            self.end_game()

        # All aliens dead, next wave
        # If the ship is exploding this waits until it is back
        #
        elif self.grid.alien_count == 0 and self.state == 'playing':
            self.wave += 1
            self.start_wave()

    # Boss killed: pay the bonus and move on to the next wave
    #
    def check_boss_dead(self):
        if self.boss.is_dead() and self.state == 'playing':
            bonus = self.boss.bonus()
            self.player.add_score(bonus)
            self.sounds.play("explosion")
            self.wave += 1
            self.start_wave()
            self.bonus_text = "BOSS BONUS " + str(bonus)

    # Check the player bullet against the aliens, boss, mystery ship and shields
    #
    def check_player_bullet(self):
        bullet = self.player.bullet
        if bullet is None:
            return

        # Boss hit, no points per hit, the bonus is paid when it dies
        #
        if self.boss is not None:
            if self.boss.hit(bullet):
                self.player.bullet_hit()
                self.sounds.play("alien_hit")
                return

        # Alien hit
        #
        else:
            points = self.grid.hit(bullet)
            if points > 0:
                self.player.add_score(points)
                self.player.bullet_hit()
                self.sounds.play("alien_hit")
                return

        # Mystery ship hit
        #
        if self.mystery is not None and bullet.colliderect(self.mystery_rect()):
            self.player.add_score(self.mystery['points'])
            self.player.bullet_hit()
            self.mystery = None
            self.sounds.play("alien_hit")
            return

        # Shield hit, the player bullet chips it too
        #
        for shield in self.shields:
            if shield.hit(bullet):
                self.player.bullet_hit()
                return

    # Hitbox of the mystery ship
    #
    def mystery_rect(self):
        return pygame.Rect(int(self.mystery['x']), utils.MYSTERY_Y,
                           utils.MYSTERY_WIDTH, utils.MYSTERY_HEIGHT)

    # Mystery ship flies across the top every so often
    #
    def update_mystery(self, dt):

        # Count down to the next flyby
        #
        if self.mystery is None:
            self.mystery_timer -= dt
            if self.mystery_timer <= 0:

                # Start from a random side
                #
                if random.random() < 0.5:
                    start, direction = -utils.MYSTERY_WIDTH, 1
                else:
                    start, direction = utils.X, -1
                self.mystery = {
                    'x': float(start),
                    'dir': direction,
                    'points': random.choice(utils.MYSTERY_POINTS),
                }
            return

        # Fly across, gone once it leaves the other side
        #
        self.mystery['x'] += self.mystery['dir'] * utils.MYSTERY_SPEED
        if self.mystery['x'] < -utils.MYSTERY_WIDTH or self.mystery['x'] > utils.X:
            self.mystery = None
            self.mystery_timer = random.randint(utils.MYSTERY_MIN_DELAY, utils.MYSTERY_MAX_DELAY)

    # Aliens shoot at random, the boss shoots volleys
    #
    def update_alien_fire(self, dt):
        if self.boss is not None:
            volley = self.boss.shoot(dt)
            if volley:
                self.alien_bullets.extend(volley)
                self.sounds.play("alien_shot")
            return

        self.fire_timer -= dt
        if self.fire_timer <= 0:
            self.fire_timer = random.randint(utils.ALIEN_FIRE_MIN, utils.ALIEN_FIRE_MAX)

            # Only a few alien bullets in the air at once
            #
            if len(self.alien_bullets) < utils.ALIEN_MAX_BULLETS:
                bullet = self.grid.shoot()
                if bullet is not None:
                    self.alien_bullets.append(bullet)
                    self.sounds.play("alien_shot")

    # Move the alien bullets and check what they hit
    #
    def update_alien_bullets(self):
        remaining = []
        for bullet in self.alien_bullets:
            bullet.y += utils.ALIEN_BULLET_SPEED

            # Left the bottom of the screen
            #
            if bullet.top > utils.Y:
                continue

            # Chips a shield
            #
            hit_shield = False
            for shield in self.shields:
                if shield.hit(bullet):
                    hit_shield = True
                    break
            if hit_shield:
                continue

            # Hit the player, lose a life
            #
            if self.player.alive and bullet.colliderect(self.player.get_rect()):
                self.player_hit()
                return
            remaining.append(bullet)
        self.alien_bullets = remaining

    # Player was hit
    #
    def player_hit(self):
        self.player.lose_life()
        self.player.explode()
        self.sounds.play("explosion")
        self.alien_bullets = []

        # Out of lives, game over
        #
        if self.player.lives <= 0:
            self.end_game()

        # Otherwise play the explosion, wait 2 seconds, then respawn (no message)
        #
        else:
            self.set_wait("", utils.EXPLOSION_TIME + utils.RESPAWN_TIME)

    # Draw a line of text, centered on x
    #
    def draw_text(self, text, font, color, cx, y):
        image = font.render(text, True, color)
        self.screen.blit(image, (cx - image.get_width() // 2, y))

    # Draw everything
    #
    def draw(self):
        self.screen.fill(utils.BLACK)
        self.stars.draw(self.screen)

        # Name entry and scoreboard have their own full screens
        #
        if self.state in ('name_entry', 'scoreboard'):
            self.draw_scoreboard()
            return

        # The game board
        #
        if self.boss is None:
            self.grid.draw(self.screen)
        else:
            self.boss.draw(self.screen)
        for shield in self.shields:
            shield.draw(self.screen)
        self.player.draw(self.screen)
        for bullet in self.alien_bullets:
            pygame.draw.rect(self.screen, utils.YELLOW, bullet)
        if self.mystery is not None:
            self.draw_mystery()
        self.draw_hud()

        # Messages on top of the board
        #
        if self.state == 'waiting' and self.wait_text:
            self.draw_text(self.wait_text, self.font_big, utils.WHITE, utils.X // 2, 300)
            if self.bonus_text:
                self.draw_text(self.bonus_text, self.font_med, utils.YELLOW, utils.X // 2, 370)
        elif self.state == 'game_over':
            self.draw_text("GAME OVER", self.font_big, utils.RED, utils.X // 2, 280)
            self.draw_text("SCORE  " + str(self.player.score), self.font_med, utils.WHITE, utils.X // 2, 340)

    # Mystery ship picture
    #
    def draw_mystery(self):
        rect = self.mystery_rect()
        pygame.draw.ellipse(self.screen, utils.RED, (rect.x, rect.y + 6, rect.width, rect.height - 6))
        pygame.draw.ellipse(self.screen, utils.PINK, (rect.x + 12, rect.y, rect.width - 24, 14))

    # HUD: score, wave, boss bonus, ground line and lives
    #
    def draw_hud(self):

        # Score and wave across the top
        #
        score = self.font_med.render("SCORE  " + str(self.player.score).zfill(5), True, utils.WHITE)
        self.screen.blit(score, (20, 15))
        wave = self.font_med.render("WAVE  " + str(self.wave), True, utils.WHITE)
        self.screen.blit(wave, (utils.X - wave.get_width() - 20, 15))

        # Current boss bonus, under the health bar
        #
        if self.boss is not None and not self.boss.is_dead():
            self.draw_text("BONUS " + str(self.boss.bonus()), self.font_small, utils.YELLOW, utils.X // 2, 74)

        # Ground line
        #
        pygame.draw.line(self.screen, utils.GREEN, (0, utils.GROUND_Y), (utils.X, utils.GROUND_Y), 2)

        # Lives, a number and a ship icon for each spare life
        #
        lives = self.font_med.render("LIVES  " + str(self.player.lives), True, utils.WHITE)
        self.screen.blit(lives, (20, 662))
        for i in range(max(0, self.player.lives - 1)):
            ix = 150 + i * 40
            pygame.draw.rect(self.screen, utils.GREEN, (ix, 673, 28, 10))
            pygame.draw.rect(self.screen, utils.GREEN, (ix + 11, 668, 6, 6))

    # Top 5 screen with the name entry
    #
    def draw_scoreboard(self):
        self.draw_text("TOP 5 SCORES", self.font_big, utils.YELLOW, utils.X // 2, 60)

        # The 5 rows from the txt file
        #
        top = scores.top_five(utils.SCORE_PATH)
        for i in range(utils.TOP_N):
            if i < len(top):
                name, score = top[i]
                line = str(i + 1) + "    " + name + "    " + str(score).rjust(6)
            else:
                line = str(i + 1) + "    NONE         0"

            # Highlight the name the player just saved
            #
            color = utils.GREEN if (self.state == 'scoreboard' and i < len(top) and top[i][0] == self.name) else utils.WHITE
            self.draw_text(line, self.font_med, color, utils.X // 2, 150 + i * 45)

        # Final score of this run
        #
        self.draw_text("YOUR SCORE  " + str(self.player.score), self.font_med, utils.CYAN, utils.X // 2, 400)

        # Typing the name
        #
        if self.state == 'name_entry':
            self.draw_text("ENTER NAME", self.font_med, utils.WHITE, utils.X // 2, 450)

            # The arcade font has no underscore, so each letter slot gets a drawn line under it
            #
            for i in range(utils.NAME_LEN):
                sx = utils.X // 2 + (i - 1) * 50
                if i < len(self.name):
                    self.draw_text(self.name[i], self.font_big, utils.WHITE, sx, 480)
                pygame.draw.line(self.screen, utils.WHITE, (sx - 18, 535), (sx + 18, 535), 4)
            if len(self.name) == utils.NAME_LEN:
                self.draw_text("PRESS ENTER TO SAVE", self.font_small, utils.GRAY, utils.X // 2, 560)

        # Saved, play again or quit
        #
        else:
            self.draw_text("SCORE SAVED", self.font_med, utils.GREEN, utils.X // 2, 470)
            self.draw_text("ENTER TO PLAY AGAIN     ESC TO QUIT", self.font_small, utils.GRAY, utils.X // 2, 520)
#
# End of file
