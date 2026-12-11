# AI functions: scores boards and uses minimax to pick the best move

# Scores and board sizes come from settings, and the game rules come from board
from settings import rows, cols, empty, human, ai, win_score, mover_can_win, double_threat, ai_single_threat, human_single_threat, ai_three, human_three, ai_two, human_two, column_bonus, search_order
from board import isValidColumn, getNextOpenRow, dropPiece, checkWin, createBoard

# These two variables are shared by minimax and findMove
boardsChecked = 0       # how many boards minimax has looked at for this move
progressCheck = None    # a function to call now and then while the AI thinks


# minimax can be many calls deep, and raising this error gets out of all of them at once
class SearchStopped(Exception):
    """Used to stop the AI early. reason is "home" or "quit"."""
    def __init__(self, reason):
        # Set up the normal Python error, then save why the search stopped
        super().__init__(reason)
        self.reason = reason


def evaluateWindow(window):
    """Score one group of 4 cells. Positive is good for the AI."""
    # 3 AI pieces and 1 empty spot: AI is close to a win
    if window.count(ai) == 3 and window.count(empty) == 1:
        return ai_three
    # 2 AI pieces and 2 empty spots: a possible future 4
    elif window.count(ai) == 2 and window.count(empty) == 2:
        return ai_two
    # Same checks for the human (negative scores)
    elif window.count(human) == 3 and window.count(empty) == 1:
        return human_three
    elif window.count(human) == 2 and window.count(empty) == 2:
        return human_two
    # Anything else (like a mix of both colours) is worth nothing
    else:
        return 0

def scorePosition(board):
    """Score the whole board from the AI's point of view (Tiers 3 and 4)."""
    score = 0
    # horizontal windows
    # A window is 4 spots in a line, and every possible window gets scored
    for r in range(rows):
        for c in range(cols - 3):
            window = [board[r][c], board[r][c+1], board[r][c+2], board[r][c+3]]
            score += evaluateWindow(window)

    # vertical window check
    # Stop 3 rows early so the window doesn't go off the top
    for r in range(rows - 3):
        for c in range(cols):
            window = [board[r][c], board[r+1][c], board[r+2][c], board[r+3][c]]
            score += evaluateWindow(window)
    # diganol upwards window check
    # Each spot is 1 row up and 1 column right from the last one
    for r in range(rows - 3):
        for c in range(cols - 3):
            window = [board[r][c], board[r+1][c+1], board[r+2][c+2], board[r+3][c+3]]
            score += evaluateWindow(window)
    # diganol downwards window check
    # Start at row 3 because each spot goes down 1 row and right 1 column
    for r in range(3, rows):
        for c in range(cols - 3):
            window = [board[r][c], board[r-1][c+1], board[r-2][c+2], board[r-3][c+3]]
            score += evaluateWindow(window)
    # column bonus: pieces near the middle are worth more
    for r in range(rows):
        for c in range(cols):
            # Add points for the AI's pieces and take them away for the human's
            if board[r][c] == ai:
                score += column_bonus[c]
            elif board [r][c] == human:
                score -= column_bonus[c]

    return score

# List the columns that can still be played, middle columns first
# (checking good moves first makes the search better)
def getValidColumns(board):
    valid = []
    # Use search_order and skip any full columns
    for col in search_order:
        if isValidColumn(board, col):
            valid.append(col)
    return valid

# Minimax: look ahead "depth" moves and return the best score the AI can force
# maximizing is True on the AI's turn, False on the human's turn
# alpha is the best score the AI can already guarantee (only goes up)
# beta is the lowest score the human can already hold the AI to (only goes down)
# useAlphaBeta turns the early cutoffs on or off (the AI picks the same move either way)
def minimax(board, depth, alpha, beta, maximizing, useAlphaBeta=True):
    # global lets this function change the variable at the top of the file
    global boardsChecked
    boardsChecked += 1
    # Every 500 boards, let the game check if the player wants to leave
    if progressCheck is not None and boardsChecked % 500 == 0:
        progressCheck()

    # Find every column that can still be played
    valid = getValidColumns(board)

    # base cases: game over or out of depth
    # Adding depth makes a faster win score higher (and a faster loss lower)
    if checkWin(board, ai):
        return win_score + depth
    if checkWin(board, human):
        return -(win_score + depth)
    # Board full: draw
    if len(valid) == 0:
        return 0
    # Stop looking ahead and just score the board
    if depth == 0:
        return scorePosition(board)

    # recursive case
    if maximizing:
        # AI's turn: try each column and keep the highest score
        # Start as low as possible so any real score is higher
        best = float('-inf')
        for col in valid:
            # Try the AI's move in this column
            row = getNextOpenRow(board, col)
            dropPiece(board, row, col, ai)
            # Find out how good it is after the human replies
            score = minimax(board, depth - 1, alpha, beta, False, useAlphaBeta)
            board[row][col] = empty      # undo the move
            # Keep the higher score
            best = max(best, score)
            # Raise alpha if the AI found something better
            alpha = max(alpha, best)
            # The human already has a better option, so skip the other columns
            if useAlphaBeta and alpha >= beta:
                break
        return best
    else:
        # Human's turn: assume they pick the move with the lowest score
        # Start as high as possible so any real score is lower
        best = float('inf')
        for col in valid:
            # Try the human's move in this column
            row = getNextOpenRow(board, col)
            dropPiece(board, row, col, human)
            # Find out how good it is for the AI after the AI replies
            score = minimax(board, depth - 1, alpha, beta, True, useAlphaBeta)
            board[row][col] = empty      # undo the move
            # Keep the lower score
            best = min(best, score)
            # Lower beta if the human found something better for them
            beta = min(beta, best)
            # The AI already has an option at least this good, so skip the other columns
            if useAlphaBeta and alpha >= beta:
                break
        return best

# Copy the board so the AI can try moves without changing the real one
# Scoring always treats "ai" as the player choosing a move,
# so the colours get swapped when the AI is playing red
def makeSearchBoard(board, piece):
    newBoard = []
    # Copy the board one row at a time
    for row in board:
        newRow = []
        # Copy each spot, and swap red and yellow if the AI is red
        for spot in row:
            if piece == human and spot == human:
                newRow.append(ai)
            elif piece == human and spot == ai:
                newRow.append(human)
            else:
                # Empty spots stay empty, and pieces stay the same if the AI is yellow
                newRow.append(spot)
        newBoard.append(newRow)
    return newBoard

# Try every column and return the best one, every column's score, and the boards checked
# piece is the colour the AI is playing
# exactScores gets every column's real score. Without it, alpha-beta can stop early
# on a column, so that column's score may only be a limit and not its real score
def findMove(board, diffcuilty, piece=ai, useAlphaBeta=True, exactScores=False, onProgress=None):
    global boardsChecked, progressCheck
    # Start the count at 0 for each new move
    boardsChecked = 0
    progressCheck = onProgress

    # Only the copy gets changed while the AI thinks
    searchBoard = makeSearchBoard(board, piece)
    scores = [None] * cols       # None means the column is full
    # Start as low as possible so the first column always becomes the best so far
    bestScore = float('-inf')
    bestCol = None

    for col in getValidColumns(searchBoard):
        # bestScore is alpha, so worse columns get cut early (unless we need exact scores)
        if exactScores:
            alpha = float('-inf')
        else:
            alpha = bestScore

        row = getNextOpenRow(searchBoard, col)
        dropPiece(searchBoard, row, col, ai)             # try the AI's move
        # the other player replies next
        score = minimax(searchBoard, diffcuilty-1, alpha, float('inf'), False, useAlphaBeta)
        searchBoard[row][col] = empty                    # undo
        # Save this column's score so it can be shown on the screen
        scores[col] = score
        # Only a higher score replaces the best, so a tie keeps the column checked first
        if score > bestScore:
            bestScore = score
            bestCol = col
    return bestCol, scores, boardsChecked

# Return only the best column
# diffcuilty is how many moves ahead to look
def bestMove(board, diffcuilty):
    # findMove returns 3 things, but only the column is needed here
    col, scores, boards = findMove(board, diffcuilty)
    return col
