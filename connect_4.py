# Connect 4
# Author Kaiden Bowen
# To create a AI to play connect 4 agianst
# Final project
# Date November 22th 2026

# Main game file: run this one to play
# Red pieces are always "human" and yellow pieces are always "ai" on the board,
# even in 2 Players and AI vs AI. player_names in settings.py has the names to show.
import random
import time
import pygame
from settings import (width, height, square_size, human, ai, rows, cols, red, yellow, white, black,
                      fps, ai_pause, player_names, ai_players)
from board import createBoard, isValidColumn, getNextOpenRow, dropPiece, checkWin
from ai import findMove, SearchStopped
from graphics import drawBoard, drawHeader, drawResults, animateDrop, animateCoinFlip
from menu import defaultOptions, showHome

# The colour to use for each player
colours = {human: red, ai: yellow}


# Make the text for whose turn it is
def turnText(name):
    # "You's turn" would sound wrong, so "You" needs its own text
    if name == "You":
        return "Your turn"
    return name + "'s turn"


# Make the text for who won
def winText(name):
    # "You" needs its own text here too
    if name == "You":
        return "You win!"
    return name + " wins!"


def checkForExit():
    """Return "quit" if the window was closed, "home" if Esc was pressed, or None."""
    # Only take close-window and key press events, and leave the others waiting
    for event in pygame.event.get([pygame.QUIT, pygame.KEYDOWN]):
        if event.type == pygame.QUIT:
            return "quit"
        if event.key == pygame.K_ESCAPE:
            return "home"
    # Nobody wants to leave
    return None


def stopSearchOnExit():
    """The AI calls this while it thinks, so the window keeps responding."""
    reason = checkForExit()
    # This error stops minimax right away, and playGame catches it
    if reason is not None:
        raise SearchStopped(reason)


def waitForColumn(board, options):
    """Wait for a player to click a column. Returns a column, "home" or "quit"."""
    clock = pygame.time.Clock()
    # Throw away clicks made during the animation or the AI's turn
    pygame.event.clear(pygame.MOUSEBUTTONDOWN)

    # Keep checking until the player picks a column or leaves
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "home"
                # 1-6 still changes the AI's level during a game
                if options["mode"] == "Player vs AI" and pygame.K_1 <= event.key <= pygame.K_6:
                    options["yellowLevel"] = event.key - pygame.K_0
                    print("Difficulty set to", options["yellowLevel"])
            # button 1 is the left mouse button
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Divide the click's x position by the square size to get the column
                col = event.pos[0] // square_size
                # Ignore clicks on full columns
                if isValidColumn(board, col):
                    return col
        # Wait a little so the loop doesn't use too much of the computer
        clock.tick(fps)


def waitToContinue():
    """Wait for a click or key press. Returns "home" or "quit"."""
    clock = pygame.time.Clock()
    # Throw away old clicks and key presses so they don't skip this screen
    pygame.event.clear([pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN])
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                return "home"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                return "home"
        clock.tick(fps)


def makeResults(result, moves, options, names, totals):
    """Make the lines of text for the results screen."""
    # Start with the result and game info ("" makes a blank line)
    lines = [result, "Moves played: " + str(moves),
             "Alpha-beta: " + ("ON" if options["alphaBeta"] else "OFF"), ""]
    # Add the totals for each AI that played
    for piece in ai_players[options["mode"]]:
        total = totals[piece]
        level = options["redLevel"] if piece == human else options["yellowLevel"]
        lines.append(f"{names[piece]} (level {level})")
        # Only work out the average if the AI moved, so it never divides by 0
        if total["moves"] > 0:
            average = total["time"] / total["moves"]
            # .3f means 3 numbers after the decimal
            lines.append(f"Average time: {average:.3f} s    Total time: {total['time']:.2f} s")
            # The , adds commas to big numbers, like 1,000
            lines.append(f"Boards checked: {total['boards']:,}")
        else:
            lines.append("No moves played")
        lines.append("")
    # Exact scores need more boards, so say that they were on
    if options["showScores"] and options["alphaBeta"]:
        lines.append("Column scores were on, so alpha-beta cut less")
    return lines


def playGame(screen, options):
    """Play one game. Returns "home" or "quit"."""
    # Get the names and players for this game mode
    mode = options["mode"]
    names = player_names[mode]
    aiPieces = ai_players[mode]      # which colours the AI plays

    # Start a new game
    board = createBoard()
    moves = 0
    scores = None       # the AI's latest column scores
    bestCol = None      # the column the AI picked
    stats = ""          # the AI's latest time and boards checked
    # Add up each player's AI stats for the results screen (they stay 0 for people)
    totals = {human: {"moves": 0, "time": 0, "boards": 0},
              ai: {"moves": 0, "time": 0, "boards": 0}}

    # Decide who goes first
    screen.fill(black)
    if options["first"] == "Coin flip":
        turn = random.choice([human, ai])    # 50/50 chance
        animateCoinFlip(screen, turn, names)
    else:
        turn = options["first"]
    drawBoard(screen, board)

    # Main game loop: one move each time through
    while True:
        # Show whose turn it is, plus the AI's latest scores and stats if they are on
        drawHeader(screen, turnText(names[turn]), colours[turn], stats, scores, bestCol)

        if turn in aiPieces:
            # The AI picks its move
            level = options["redLevel"] if turn == human else options["yellowLevel"]
            # Save the time before and after the search to see how long it took
            startTime = time.perf_counter()
            try:
                col, newScores, boards = findMove(board, level, turn, options["alphaBeta"],
                                                  options["showScores"], stopSearchOnExit)
            # The player left while the AI was thinking
            except SearchStopped as stopped:
                return stopped.reason
            seconds = time.perf_counter() - startTime
            print(names[turn], "plays column", col + 1)

            # Add this move to the AI's totals
            totals[turn]["moves"] += 1
            totals[turn]["time"] += seconds
            totals[turn]["boards"] += boards
            # Only save the scores and stats if their settings are on
            if options["showScores"]:
                scores = newScores
                bestCol = col
            if options["showStats"]:
                onOff = "ON" if options["alphaBeta"] else "OFF"
                stats = f"{names[turn]}: {seconds:.3f} s, {boards:,} boards, alpha-beta {onOff}"
            # Show the new scores and stats before the piece drops
            drawHeader(screen, turnText(names[turn]), colours[turn], stats, scores, bestCol)

            # Slow down AI vs AI so people can follow it
            if mode == "AI vs AI":
                pygame.time.wait(ai_pause)
        else:
            # A person picks the move
            col = waitForColumn(board, options)
            # They might have left instead of picking a column
            if col == "home" or col == "quit":
                return col

        # Play the move (this works for every kind of player)
        # Find the spot, show the piece falling, then add it to the board
        row = getNextOpenRow(board, col)
        animateDrop(screen, row, col, turn)
        dropPiece(board, row, col, turn)
        moves += 1
        drawBoard(screen, board)

        # Check if the game is over
        if checkWin(board, turn):
            result = winText(names[turn])
            resultColour = colours[turn]
            break
        # The board is full and nobody won
        if moves == rows * cols:
            result = "It's a draw!"
            resultColour = white
            break

        # Let people leave between moves, even in AI vs AI
        reason = checkForExit()
        if reason is not None:
            return reason

        # Switch to the other player
        if turn == human:
            turn = ai
        else:
            turn = human

    # Show who won, then the results screen if it is turned on
    print(result)
    drawHeader(screen, result, resultColour, "Click or press any key to continue", scores, bestCol)
    reason = waitToContinue()
    # 2 Players has no AI, so it has no stats to show
    if reason == "home" and options["showStats"] and len(aiPieces) > 0:
        drawResults(screen, makeResults(result, moves, options, names, totals))
        reason = waitToContinue()
    return reason


# Set up the window and run the program
def main():
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Connect 4")
    # These settings are kept between games until the window is closed
    options = defaultOptions()

    # Go back and forth between the home screen and games until someone quits
    while showHome(screen, options) == "start":
        if playGame(screen, options) == "quit":
            break

    pygame.quit()


# Only start the game when this file is run directly
if __name__ == "__main__":
    main()
