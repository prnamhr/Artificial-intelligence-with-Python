"""
Tic Tac Toe Player
"""

import math

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns the player who has the next turn on the board.
    """
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)

    if x_count == o_count:
        return X
    else:
        return O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    possible_actions = set()
    for i in range(len(board)):
        for j in range(len(board[i])):
            if board[i][j] == EMPTY:
                possible_actions.add((i, j))
    return possible_actions


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    if action not in actions(board):
        raise ValueError("Invalid action")

    # Deep copy the board to avoid modifying the original board
    new_board = [[cell for cell in row] for row in board]

    # Determine whose turn it is
    current_player = player(board)

    # Apply the action to the new board
    i, j = action
    new_board[i][j] = current_player

    return new_board


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    for row in board:
        if row[0] == row[1] == row[2] and row[0] is not None:
            return row[0]

    # Check columns
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] is not None:
            return board[0][j]

    # Check diagonals
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        return board[0][2]

    # No winner
    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if winner(board) is not None:
        return True

    for row in board:
        for cell in row:
            if cell is None:
                return False
    return True


def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    winner_player = winner(board)
    if winner_player == X:
        return 1
    elif winner_player == O:
        return -1
    else:
        return 0


def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None

    current_player = player(board)

    if current_player == X:
        best_value = float('-inf')
        best_action = None
        # Iterate through all possible actions
        for action in actions(board):
            # Get the minimum value from result of applying action
            value = min_value(result(board, action))
            # Update best value and action if value is greater
            if value > best_value:
                best_value = value
                best_action = action
    else:
        best_value = float('inf')
        best_action = None
        # Iterate through all possible actions
        for action in actions(board):
            # Get the maximum value from result of applying action
            value = max_value(result(board, action))
            # Update best value and action if value is smaller
            if value < best_value:
                best_value = value
                best_action = action

    return best_action


def max_value(board):
    """
    Returns the maximum utility that the current player can obtain.
    """
    if terminal(board):
        return utility(board)

    v = float('-inf')
    # Iterate through all possible actions
    for action in actions(board):
        # Get the maximum value from result of applying action
        v = max(v, min_value(result(board, action)))
    return v


def min_value(board):
    """
    Returns the minimum utility that the current player can obtain.
    """
    if terminal(board):
        return utility(board)

    v = float('inf')
    # Iterate through all possible actions
    for action in actions(board):
        # Get the minimum value from result of applying action
        v = min(v, max_value(result(board, action)))
    return v
