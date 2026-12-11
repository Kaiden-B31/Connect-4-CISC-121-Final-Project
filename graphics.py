# Graphics functions: drawing the board, messages, results, and animations
# The top left corner of the window is (0, 0), and y gets bigger going down
# Drawings only show up in the window after pygame.display.update()

import math
import pygame
from settings import (rows, cols, empty, human, ai, width, height, square_size, radius, blue, black, red, yellow, white,
                      fps, gravity, bounce, coin_size, coin_frames, toss_height, win_score, bright_green)


def drawBoard(screen, board):
    """Draw the blue board and every piece. Row 0 is drawn at the bottom."""
    # Go through every spot on the board
    for r in range(rows):
        for c in range(cols):
            # Find the top left corner of this square in pixels
            x = c * square_size
            y = (rows - r) * square_size          # the flip
            # Draw the blue square
            pygame.draw.rect(screen, blue, (x, y, square_size, square_size))

            colour = black                        # empty hole
            if board[r][c] is human:
                colour = red
            elif board[r][c] is ai:
                colour = yellow

            # Draw the piece (or the empty hole) in the middle of the square
            centre = (x + square_size // 2, y + square_size // 2)
            pygame.draw.circle(screen, colour, centre, radius)
    # Show everything that was just drawn
    pygame.display.update()


def drawMessage(screen, message, colour):
    """Show a message in the empty row above the board."""
    # Cover the old message before drawing the new one
    pygame.draw.rect(screen, black, (0, 0, width, square_size))
    # Turn the words into a picture that can be drawn (None means the default font)
    font = pygame.font.Font(None, 60)
    text = font.render(message, True, colour)
    # Centre the text in the top row
    screen.blit(text, text.get_rect(center=(width // 2, square_size // 2)))
    pygame.display.update()


def scoreText(score):
    """Turn a column score into short text."""
    if score is None:
        return "-"              # the column is full
    # minimax adds depth to win_score, so a forced win is win_score or higher
    if score >= win_score:
        return "WIN"
    # A forced loss is the same thing, but negative
    if score <= -win_score:
        return "LOSS"
    # Otherwise show the number
    return str(score)


def drawHeader(screen, message, colour, stats="", scores=None, bestCol=None):
    """Show a message, and the AI's stats and column scores if there are any."""
    # With nothing extra to show, use the normal big message
    if stats == "" and scores is None:
        drawMessage(screen, message, colour)
        return

    # Cover the old header
    pygame.draw.rect(screen, black, (0, 0, width, square_size))
    # Top line: whose turn it is or who won
    text = pygame.font.Font(None, 44).render(message, True, colour)
    screen.blit(text, text.get_rect(center=(width // 2, 20)))
    # Second line: the AI's stats, or how to continue when the game is over
    text = pygame.font.Font(None, 28).render(stats, True, white)
    screen.blit(text, text.get_rect(center=(width // 2, 52)))

    # Put each score above its column, with the AI's pick in green
    if scores is not None:
        font = pygame.font.Font(None, 32)
        for c in range(cols):
            if c == bestCol:
                scoreColour = bright_green
            else:
                scoreColour = white
            # Draw the score above the middle of its column
            text = font.render(scoreText(scores[c]), True, scoreColour)
            screen.blit(text, text.get_rect(center=(c * square_size + square_size // 2, 84)))
    pygame.display.update()


def drawResults(screen, lines):
    """Show the results screen, with one line of text per row."""
    # Clear the whole window
    screen.fill(black)
    # y is how far down the next line goes
    y = 60
    for i in range(len(lines)):
        # The first line is the result, so make it bigger
        if i == 0:
            size = 70
        else:
            size = 36
        # Draw this line in the middle of the window
        text = pygame.font.Font(None, size).render(lines[i], True, white)
        screen.blit(text, text.get_rect(center=(width // 2, y)))
        # Move down for the next line
        y += size + 8
    # Tell the player how to leave, at the bottom of the window
    text = pygame.font.Font(None, 30).render("Click or press any key to go home", True, yellow)
    screen.blit(text, text.get_rect(center=(width // 2, height - 30)))
    pygame.display.update()


def animateDrop(screen, row, col, piece):
    """Show a piece falling into its spot with a small bounce."""
    # Pick the piece's colour
    if piece == human:
        colour = red
    else:
        colour = yellow

    # x and y are the centre of the piece
    x = col * square_size + square_size // 2
    y = square_size // 2                                    # start in the top row
    landing = (rows - row) * square_size + square_size // 2  # where it stops
    # The piece starts still, then gravity speeds it up
    speed = 0
    background = screen.copy()      # picture of the board without the new piece
    clock = pygame.time.Clock()

    # Each time through this loop is one frame of the animation
    falling = True
    while falling:
        # Gravity makes the piece speed up as it falls
        speed += gravity
        y += speed

        # The piece reached its spot (or went past it), so put it exactly there
        if y >= landing:
            y = landing
            # A negative speed sends the piece back up
            speed = -speed * bounce
            # Stop once the bounce is too small to notice
            if abs(speed) < gravity * 2:
                falling = False

        # Draw the saved board, then the piece in its new spot
        screen.blit(background, (0, 0))
        pygame.draw.circle(screen, colour, (x, int(y)), radius)
        pygame.display.update()
        pygame.event.pump()         # keeps the window responding
        clock.tick(fps)             # keeps the animation at a steady speed

    # Put the saved board back; drawBoard draws the landed piece
    screen.blit(background, (0, 0))


def makeCoinSide(label, colour):
    """Make a picture of one side of the coin."""
    side = pygame.Surface((coin_size, coin_size), pygame.SRCALPHA)   # see-through corners
    middle = coin_size // 2
    pygame.draw.circle(side, white, (middle, middle), middle)        # white edge
    pygame.draw.circle(side, colour, (middle, middle), middle - 8)
    # Make the text smaller until it fits on the coin
    size = 90
    text = pygame.font.Font(None, size).render(label, True, black)
    while text.get_width() > coin_size - 50:
        size -= 5
        text = pygame.font.Font(None, size).render(label, True, black)
    # Put the text in the middle of the coin
    side.blit(text, text.get_rect(center=(middle, middle)))
    return side


def animateCoinFlip(screen, winner, names):
    """Flip a coin that lands on the winner's side. names has each side's name."""
    # Make both sides of the coin once, before the animation starts
    humanSide = makeCoinSide(names[human].upper(), red)
    aiSide = makeCoinSide(names[ai].upper(), yellow)

    # The coin starts on red, so an even number of half turns ends on red
    # and an odd number ends on yellow
    # A half turn changes which side is facing us
    if winner == human:
        halfTurns = 10
    else:
        halfTurns = 11

    drawMessage(screen, "Flipping a coin...", white)
    clock = pygame.time.Clock()

    # Each time through this loop is one frame of the animation
    for frame in range(coin_frames + 1):
        progress = frame / coin_frames      # goes from 0 (start) to 1 (end)

        # Spin fast at first, then slow down
        angle = math.pi * halfTurns * (1 - (1 - progress) ** 2)
        # cos is positive when red faces us and negative when yellow does
        facing = math.cos(angle)
        # Use the side that is facing us
        if facing >= 0:
            side = humanSide
        else:
            side = aiSide

        # Squash the coin so it looks like it is turning
        # facing is close to 0 when the coin is edge-on, and max keeps it at least 1 pixel tall
        coinHeight = max(1, int(coin_size * abs(facing)))
        coin = pygame.transform.smoothscale(side, (coin_size, coinHeight))

        # sin makes the coin go up and then come back down
        y = height - 200 - toss_height * math.sin(math.pi * progress)

        # Cover the last frame, then draw the coin in its new spot
        pygame.draw.rect(screen, black, (0, square_size, width, height - square_size))
        screen.blit(coin, coin.get_rect(center=(width // 2, int(y))))
        pygame.display.update()
        pygame.event.pump()         # keeps the window responding
        clock.tick(fps)

    # Show who won the flip
    if names[winner] == "You":
        message = "You go first!"
    else:
        message = names[winner] + " goes first!"
    # Show the message in the winner's colour
    if winner == human:
        drawMessage(screen, message, red)
    else:
        drawMessage(screen, message, yellow)
    # Leave the message up for 1.5 seconds
    pygame.time.wait(1500)


# Quick test: only runs when graphics.py is run directly
if __name__ == "__main__":
    from board import createBoard, dropPiece

    # Open a window
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Connect 4")

    # Make a board with one piece of each colour
    board = createBoard()
    dropPiece(board, 0, 3, human)     # red at the bottom of the middle column
    dropPiece(board, 1, 3, ai)        # yellow on top of it
    drawBoard(screen, board)

    # Keep the window open until it is closed
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
    pygame.quit()