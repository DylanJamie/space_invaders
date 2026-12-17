# make_sounds.py

# Creates the 5 wav files in assests/sounds, run again after changing a sound
# The game only needs the wav files, not this script

# In this file:
# - A tone that slides from one pitch to another
# - Noise for the hits and explosions
# - Writing the wav files

# imports
#
import array
import math
import os
import random
import wave
import utils

# Samples per second
#
RATE = 44100

# A square wave that slides from start to end pitch, fade makes it die out
#
def sweep(start, end, seconds, fade=True):
    samples = []
    phase   = 0.0
    total   = int(RATE * seconds)
    for i in range(total):
        part   = i / total
        phase += (start + (end - start) * part) / RATE
        value  = 0.5 if phase % 1.0 < 0.5 else -0.5
        samples.append(value * (1 - part if fade else 1))
    return samples

# Random noise, hold is how many samples each value lasts (bigger = deeper)
#
def noise(seconds, hold):
    samples = []
    value   = 0.0
    total   = int(RATE * seconds)
    for i in range(total):
        if i % hold == 0:
            value = random.uniform(-1, 1)
        samples.append(value * (1 - i / total) ** 2)
    return samples

# The ufo warble, the pitch wobbles up and down and loops cleanly
#
def warble():
    samples = []
    phase   = 0.0
    total   = int(RATE * 0.25)
    for i in range(total):
        pitch  = 700 + 250 * math.sin(2 * math.pi * i / total)
        phase += pitch / RATE
        samples.append(0.5 * math.sin(2 * math.pi * phase))
    return samples

# Save a list of -1 to 1 samples as a 16 bit mono wav file
#
def save(name, samples):
    data = array.array("h", (int(s * 32000) for s in samples))
    with wave.open(os.path.join(utils.SOUND_DIR, name + ".wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(data.tobytes())

# Build all 5 sounds
#
def main():
    random.seed(1)
    os.makedirs(utils.SOUND_DIR, exist_ok=True)
    save("player_shot", sweep(1200, 300, 0.18))
    save("alien_shot",  sweep(400, 150, 0.22))
    save("ufo",         warble())
    save("alien_hit",   noise(0.15, 6))
    save("explosion",   noise(0.8, 30))

# End main
#
if __name__ == "__main__":
    main()
#
# End of file
