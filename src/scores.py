# scores.py

# Reads and writes the high score txt file

# In this file:
# - Load the txt file
# - Sort only the top 5 (no sort() used)
# - Save a name and score (overwrite the name if it already exists)

# imports
#
import os
import utils

# Load the file, each line is NAME SCORE, returns a list of [name, score]
#
def load_scores(path):
    entries = []

    # No file yet means no scores yet
    #
    if not os.path.exists(path):
        return entries

    # Read every line that looks like NAME SCORE
    #
    with open(path, 'r') as file:
        for line in file:
            parts = line.split()
            if len(parts) == 2 and parts[1].isdigit():
                entries.append([parts[0], int(parts[1])])
    return entries

# Write the list back to the file
#
def write_scores(path, entries):
    with open(path, 'w') as file:
        for name, score in entries:
            file.write(name + " " + str(score) + "\n")

# Small sort that only orders the top 5 spots
# For each of the 5 spots find the best score from that spot down and swap it in
# Everything below the top 5 is left alone
#
def sort_top(entries):
    spots = min(utils.TOP_N, len(entries))
    for spot in range(spots):

        # Find the best score from this spot to the end of the list
        #
        best = spot
        for i in range(spot + 1, len(entries)):
            if entries[i][1] > entries[best][1]:
                best = i

        # Swap it into the spot
        #
        entries[spot], entries[best] = entries[best], entries[spot]

# Save a name and score
# Name exists: overwrite its score, otherwise: push a new entry on the end
# Then re sort the top 5, a score below the top 5 simply stays at the end
#
def save_score(path, name, score):
    entries = load_scores(path)

    # Look for the name in the file
    #
    found = False
    for entry in entries:
        if entry[0] == name:
            entry[1] = score
            found = True
            break

    # New name, push it on the end of the list
    #
    if not found:
        entries.append([name, score])

    # Put the best 5 in order and write the file
    #
    sort_top(entries)
    write_scores(path, entries)

# The 5 entries that get displayed
#
def top_five(path):
    return load_scores(path)[:utils.TOP_N]
#
# End of file
