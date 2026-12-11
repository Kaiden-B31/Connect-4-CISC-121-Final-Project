# Board functions: making, printing, and changing the board, and checking for a win
# The board is a list of rows; row 0 is the bottom row

from settings import rows, cols, empty, human, ai

# Make a new empty board (rows x cols filled with 0)
def createBoard():
    # Make each row separately so changing one row doesn't change the others
    board = [[empty for _ in range(cols)] for _ in range(rows)]
    return board

# Print the board top row first so row 0 shows up at the bottom
def printBoard(board):
    for row in reversed(board):
        print(row)

# A column is valid if it is on the board and its top spot is still empty
def isValidColumn(board, col):
    # The column is off the board
    if col < 0 or col >= cols:
        return False
    # The top spot is taken, so the column is full
    if board[rows-1][col]!=empty:
        return False
    return True

# Find the lowest empty row in a column (where a dropped piece lands)
def getNextOpenRow(board, col):
    # Start at the bottom (row 0) and go up
    for i in range(rows):
        if board[i][col]==empty:
            return i

# Place a piece at a given row and column
def dropPiece(board, row, col, piece):
    board[row][col] = piece

# Return True if the given piece has 4 in a row anywhere on the board
# Each check stops early enough that all 4 spots stay on the board
def checkWin(board, peice):
    #horzantil win check
    # Same row, 4 columns next to each other
    for i in range(rows):
        for j in range(cols-3):
            if board[i][j]==peice and board[i][j+1]==peice and board[i][j+2]==peice and board[i][j+3]==peice:
                return True
    #vertical win check
    # Same column, 4 rows next to each other
    for i in range(rows-3):
        for j in range(cols):
            if board[i][j] == peice and board[i+ 1][j] == peice and board[i+2][j] == peice and board[i+3][j] == peice:
                return True
    # diganol upwards win check
    # Go up 1 row and right 1 column each time
    for i in range(rows-3):
        for j in range(cols-3):
            if board[i][j] == peice and board[i+1][j+1] == peice and board[i+2][j+2] == peice and board[i+3][j+3] == peice:
                return True
    # diganol downwards win check
    # Go down 1 row and right 1 column each time
    for i in range(3, rows):
        for j in range(cols-3):
            if board[i][j] == peice and board[i-1][j+1] == peice and board[i-2][j+2] == peice and board[i-3][j+3] == peice:
                return True
    # No 4 in a row was found
    return False

# Test game: only runs when board.py is run directly (two humans, no AI)
if __name__ == "__main__":
    board = createBoard()
    printBoard(board)
    # Counts the moves played
    turns =0
    while turns < rows*cols:
        # Even turns are player 1, odd turns are player 2
        if turns%2 == 0:
            peice = human
        if turns%2 == 1:
            peice = ai
        # Subtract 1 because the board starts at column 0
        col = int(input("Enter the column: "))-1
        # Only play the move (and use up a turn) if the column is valid
        if isValidColumn(board, col):
            row = getNextOpenRow(board, col)
            dropPiece(board, row, col, peice)
            printBoard(board)
            turns += 1
        # Stop the game if that move won
        if checkWin (board, peice):
            print ("Winner")
            break
    # Every spot filled with no winner
    if turns == rows*cols:
        print("It is a draw!")
