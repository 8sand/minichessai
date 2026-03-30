import copy

from PlayerColor import PlayerColor

"""
Shared utility functions
"""

def count_pieces(board):
    """
    Count the total number of pieces on the board

    :param board: The board as a 2D list
    :return: The total number of pieces on the board
    """
    return sum(1 for row in board for piece in row if piece != ".")

def count_pieces_of_type(board, piece_type, color):
    """
    Count the total number of pieces of a certain type and colour on the board

    :param board: The board as a 2D list
    :param piece_type: The piece type character to count on the board
    :param color: The colour as a character (w/b) to consider
    :return: The total number of pieces that are of type piece_type on the board
    """

    return sum(1 for row in board for piece in row if piece != "." and piece[0] == color and piece[1] == piece_type)



def get_board(game_state):
    """
    Get the board as a 2D list

    :param game_state: Dictionary representing the current game state
    :return: The board as a 2D list
    """
    return game_state["board"]

def get_turn(game_state) -> PlayerColor:
    """
    Determine whose turn it is

    :param game_state: Dictionary representing the current game state
    :return: Whose turn it is
    """
    return PlayerColor(game_state["turn"])

def has_king(game_state, turn : PlayerColor):
    """
    Determines whether a player of a certain colour has a king

    :param game_state: Dictionary representing the current game state
    :param turn: The player whose turn it is represented as their colour
    :return: Whether that player has a king anymore
    """

    # Determine opposing king
    king = f"{'w' if turn == PlayerColor.BLACK else 'b'}K"
    for row in game_state["board"]:
        if king in row:
            return True
    return False

def get_piece_at(board, row, col):
    """
    Get the piece at a position

    :param board: The board as a 2D list
    :param row: Row index of the piece
    :param col: Column index of the piece
    :return: String representation of the piece. e.g. "wK" for White King

    """
    return board[row][col]

def set_piece_at(board, row, col, piece):
    """
    Place a certain piece on the board at a position

    :param board: The board as a 2D list
    :param row: Row index of the piece
    :param col: Column index of the piece
    :param piece: String representing the piece. e.g. "wK" for White King
    """
    board[row][col] = piece

def get_game_over_message(game_state):
    """
    Get the game over message in the game state dictionary

    :param game_state: Dictionary representing the current game state
    :return: The game over message as a string
    """
    return game_state["game_over_message"]

def is_game_over(game_state) -> bool:
    """
    Determines whether the game is over.

    :param game_state: Dictionary representing the current game state
    :return: Whether the game is over
    """
    board = get_board(game_state)

    # Count the number of kings on the board
    king_count = sum(row.count("wK") + row.count("bK") for row in board)
    return "game_over_message" in game_state or king_count < 2

def determine_piece_type(piece):
    """
    Determines what kind of piece it is

    :param piece: The piece string
    :return: The piece type as a character. e.g. 'K' for King
    """
    piece_str = str(piece)
    if len(piece_str) > 1:
        return piece_str[1]
    else:
        return None

def simulate_move(game_state, move):
    """
    We simulate the move on a copy of the board as not to alter the actual board's state.
    """
    new_state = copy.deepcopy(game_state)

    start_row, start_col = move[0]
    end_row, end_col = move[1]

    board = get_board(new_state)
    piece = get_piece_at(board, start_row, start_col)
    board[end_row][end_col] = piece
    board[start_row][start_col] = "."

    return new_state


def clamp(val, min_val, max_val):
    """
    Clamps a value between a minimum and maximum value

    :param val: The value to clamp
    :param min_val: The minimum bound
    :param max_val: The maximum bound
    :return: The value clamped between min and max
    """
    return max(min_val, min(val, max_val))

def to_chess_notation(move):
    """
    This performs the opposite operation as MiniChessSkeletonCode.parse_input.

    :param move: A tuple representing the move. e.g. ((1, 4), (2, 2))
    :return: The string representation of the move in chess notation. e.g. B1 C3
    """
    try:
        start, end = move
        start_row, start_col = start
        end_row, end_col = end

        start_square = f"{chr(start_col + ord('A'))}{5 - start_row}"
        end_square = f"{chr(end_col + ord('A'))}{5 - end_row}"

        return f"{start_square} {end_square}"
    except Exception as e:
        print(f"Error converting move {move} to chess notation: {e}")

    return None

def ease_in_out_quad(t):
    """
    Easing function to smoothen the upcoming AI's movement on the board.
    Uses this Javascript example translated into Python:
    https://easings.net/#easeInOutQuad

    :param t: Float between 0 and 1 representing normalized time of easing function
    :return: Float representing the smoothed progress value
    """
    return 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2
