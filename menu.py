# Home screen: pick a game mode and change the settings

import pygame
from settings import (width, human, ai, black, white, grey, green, red, fps,
                      min_depth, max_depth, player_names)


# The settings used when the game first opens
def defaultOptions():
    return {
        "mode": "Player vs AI",
        "redLevel": 4,           # only used in AI vs AI
        "yellowLevel": 4,        # the AI's level in Player vs AI
        "first": "Coin flip",    # "Coin flip", or human (red) or ai (yellow)
        "alphaBeta": True,
        "showScores": False,
        "showStats": False,
    }


def drawText(screen, text, size, colour, x, y, centre=True):
    """Draw text centred on (x, y), or starting at x if centre is False."""
    # Turn the words into a picture that can be drawn
    picture = pygame.font.Font(None, size).render(text, True, colour)
    # get_rect works out where the picture goes
    if centre:
        screen.blit(picture, picture.get_rect(center=(x, y)))
    else:
        screen.blit(picture, picture.get_rect(midleft=(x, y)))


# Every button is (rectangle, text, colour, key, value)
# Clicking a button does options[key] = value
def makeButtons(options):
    """Return the buttons and row labels that fit the current settings."""
    # labels holds the text beside the buttons and how far down it goes
    buttons = []
    labels = []
    # The names to show depend on the game mode
    mode = options["mode"]
    names = player_names[mode]

    # The three game modes across the top
    x = 25
    for name in player_names:
        # The selected mode is green and the others are grey
        colour = green if name == mode else grey
        # pygame.Rect is (x, y, width, height)
        buttons.append((pygame.Rect(x, 110, 210, 60), name, colour, "mode", name))
        # Move right for the next button
        x += 220

    # Who goes first (clicking moves to the next choice)
    y = 200
    choices = ["Coin flip", human, ai]
    current = options["first"]
    # % goes back to the first choice after the last one
    nextChoice = choices[(choices.index(current) + 1) % len(choices)]
    # Show the player's name, like You or Red AI, instead of 1 or 2
    text = current if current == "Coin flip" else names[current]
    labels.append(("Who goes first", y + 25))
    buttons.append((pygame.Rect(475, y, 200, 50), text, grey, "first", nextChoice))
    # Move down for the next row
    y += 65

    # AI levels: only show the ones this mode uses
    # Each pair is the label and the setting it changes
    levels = []
    if mode == "AI vs AI":
        levels = [("Red AI level", "redLevel"), ("Yellow AI level", "yellowLevel")]
    elif mode == "Player vs AI":
        levels = [("AI level", "yellowLevel")]
    # Make a -, the level, and a + for each AI
    for label, key in levels:
        level = options[key]
        labels.append((label, y + 25))
        # max and min keep the level between min_depth and max_depth
        buttons.append((pygame.Rect(475, y, 50, 50), "-", grey, key, max(min_depth, level - 1)))
        # This one only shows the level, so clicking it changes nothing
        buttons.append((pygame.Rect(535, y, 80, 50), str(level), black, key, level))
        buttons.append((pygame.Rect(625, y, 50, 50), "+", grey, key, min(max_depth, level + 1)))
        y += 65

    # On/off settings: only needed if an AI is playing
    if mode != "2 Players":
        for label, key in (("Alpha-beta pruning", "alphaBeta"),
                           ("Show AI column scores", "showScores"),
                           ("Show AI time and boards checked", "showStats")):
            # on is True or False, and clicking the button changes it to the other one
            on = options[key]
            labels.append((label, y + 25))
            buttons.append((pygame.Rect(575, y, 100, 50), "ON" if on else "OFF",
                            green if on else grey, key, not on))
            y += 65

    # The Start button is always there
    buttons.append((pygame.Rect(250, 610, 200, 65), "Start", red, "start", True))
    return buttons, labels


def drawHome(screen, buttons, labels):
    """Draw the whole home screen."""
    # Clear the window and draw the title
    screen.fill(black)
    drawText(screen, "Connect 4", 90, white, width // 2, 60)
    # Draw the label for each setting
    for text, y in labels:
        drawText(screen, text, 36, white, 25, y, centre=False)
    # Draw each button with its text in the middle
    for rect, text, colour, key, value in buttons:
        pygame.draw.rect(screen, colour, rect, border_radius=10)
        drawText(screen, text, 36, white, rect.centerx, rect.centery)
    pygame.display.update()


def showHome(screen, options):
    """Run the home screen. Returns "start" or "quit"."""
    # The clock stops the loop from running faster than it needs to
    clock = pygame.time.Clock()
    # Throw away clicks and keys left over from the last game
    pygame.event.clear([pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN])

    # Keep showing the home screen until the player starts a game or quits
    while True:
        # Make and draw everything again so changed settings show up
        buttons, labels = makeButtons(options)
        drawHome(screen, buttons, labels)

        # Go through everything the player did since the last time
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            # Enter does the same thing as the Start button
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return "start"
            # button 1 is the left mouse button
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Find the button that was clicked
                for rect, text, colour, key, value in buttons:
                    if rect.collidepoint(event.pos):
                        # Start begins the game
                        if key == "start":
                            return "start"
                        # Any other button changes its setting
                        options[key] = value
                # The buttons may have changed, so make them again
                buttons, labels = makeButtons(options)
        clock.tick(fps)
