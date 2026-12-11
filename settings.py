# Settings shared by all the other files

# Board size
rows = 6
cols = 7

# What each spot on the board can hold
empty = 0
human = 1
ai = 2

# ---------- AI scoring (all from the AI's point of view) ----------
# Positive numbers are good for the AI, negative numbers are good for the human

# Tier 1: game over
win_score = 1000000        # plus depth remaining for a faster win

# Tier 2: tactics at the leaf (turn-aware)
# (not used by the AI yet)
mover_can_win = 500000     # the player to move has a playable winning column
double_threat = 50000      # the other player has 2+ playable winning columns
ai_single_threat = 500     # AI has 1 playable winning column, human to move
human_single_threat = -600 # human has 1 playable winning column, AI to move

# Tier 3: window scores (a window is any 4 spots in a row)
# Human scores are a bit bigger so the AI cares more about blocking
# three = 3 pieces and 1 empty spot, two = 2 pieces and 2 empty spots
ai_three = 100
human_three = -120
ai_two = 10
human_two = -12

# Tier 4: column bonus (per piece), middle columns are worth the most
# One number per column, from left to right
column_bonus = [0, 2, 4, 6, 4, 2, 0]

# ---------- Search ----------
# These are column indexes, so 3 means column 4
search_order = [3, 2, 4, 1, 5, 0, 6]  # check middle columns first
# The level is how many moves ahead the AI looks
min_depth = 1   # lowest difficulty
max_depth = 6   # highest difficulty

# ---------- Display ----------
square_size = 100                      # pixels per cell
radius = square_size // 2 - 5          # piece size, with a small gap
width = cols * square_size             # 700
height = (rows + 1) * square_size      # 700: one extra row on top for the hover piece

# Colours are (red, green, blue), and each number goes from 0 to 255
blue = (0, 80, 200)
black = (0, 0, 0)
red = (220, 40, 40)
yellow = (240, 200, 20)
white = (255, 255, 255)
grey = (80, 80, 80)
green = (30, 150, 70)
bright_green = (80, 230, 120)

# ---------- Falling piece animation ----------
fps = 60          # frames drawn per second
gravity = 1.5     # speed added each frame (bigger = falls faster)
bounce = 0.25     # how much speed is kept after landing (0 = no bounce)

# ---------- Coin flip animation ----------
coin_size = 240      # how wide the coin is in pixels
coin_frames = 120    # how long the flip lasts (120 frames = 2 seconds)
toss_height = 160    # how high the coin goes in pixels

# ---------- Game modes ----------
# The names to show for red (human) and yellow (ai) in each mode
player_names = {
    "Player vs AI": {human: "You", ai: "AI"},
    "2 Players": {human: "Red", ai: "Yellow"},
    "AI vs AI": {human: "Red AI", ai: "Yellow AI"},
}
# Which colours the AI plays in each mode
ai_players = {
    "Player vs AI": [ai],
    "2 Players": [],
    "AI vs AI": [human, ai],
}
ai_pause = 500       # pause before each move in AI vs AI (1000 = 1 second)
