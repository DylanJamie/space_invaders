# main.py

# in control of stopping and starting the game

# imports
#
import utils
from game import Game

# main file to run Space invaders
#
def main():

    # initialize the game class
    #
    game = Game()

    # Import the start game function from the Game class
    #
    game.start_game()

    # While loop that will loop the game
    #
    while utils.RUNNING == True:

        # Import events from the Game class
        #
        game.events()

        # Update everything on the board and refresh
        #
        game.update_screen()

    # Close pygame once the loop is done
    #
    game.quit_game()

# End main
#
if __name__ == "__main__":
    main()
#
# End of file
