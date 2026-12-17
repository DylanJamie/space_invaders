# sounds.py

# Loads and plays the 5 game sounds

# In this file:
# - Loading the wav files
# - Playing a sound once
# - Looping the ufo sound while the mystery ship is on screen

# imports
#
import os
import pygame
import utils

# Name of every sound and how loud it plays (0.0 to 1.0)
#
SOUND_VOLUMES = {
    "player_shot": 0.3,
    "alien_shot":  0.3,
    "ufo":         0.25,
    "alien_hit":   0.4,
    "explosion":   0.6,
}

# Sounds class
#
class Sounds:

    # Load every sound, a computer with no audio still runs the game silently
    #
    def __init__(self):
        self.sounds      = {}
        self.ufo_playing = False

        for name, volume in SOUND_VOLUMES.items():
            path = os.path.join(utils.SOUND_DIR, name + ".wav")
            try:
                sound = pygame.mixer.Sound(path)
                sound.set_volume(volume)
                self.sounds[name] = sound
            except (pygame.error, FileNotFoundError) as error:
                print("Could not load sound", name, error)

    # Play a sound one time
    #
    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    # Turn the looping ufo sound on or off, safe to call every frame
    #
    def set_ufo(self, on):
        if on == self.ufo_playing or "ufo" not in self.sounds:
            return

        # loops=-1 repeats until stopped
        #
        if on:
            self.sounds["ufo"].play(loops=-1)
        else:
            self.sounds["ufo"].stop()
        self.ufo_playing = on
#
# End of file
