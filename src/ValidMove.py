from Utilities import get_turn, get_board, determine_piece_type, clamp, get_piece_at

"""
Functions related to validating moves
"""

def is_valid_move(game_state, move):
    """
    Check if a move is valid by seeing the list of valid moves contains it

    :param game_state: Dictionary representing the current game state
    :param move: A tuple representing the move to perform ((start_row, start_col),(end_row, end_col))

    :return: Whether the move is valid
    """
    return move in get_valid_moves(game_state)

def get_valid_moves_for_piece(board, piece_colour, row, col, piece_type):
    """
    Get the all valid moves for a certain piece

    :param board: The board as a 2D list
    :param piece_colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the piece
    :param col: Column index of the piece
    :param piece_type: The type of piece (the character at index 1 of the piece string)
    :return: A list of valid moves for a piece of a certain colour at a position on the board
    """
    if piece_type == 'K':
        return get_king_moves(board, piece_colour, row, col)
    elif piece_type == 'Q':
        return get_queen_moves(board, piece_colour, row, col)
    elif piece_type == 'B':
        return get_bishop_moves(board, piece_colour, row, col)
    elif piece_type == 'N':
        return get_knight_moves(board, piece_colour, row, col)
    elif piece_type == 'p':
        return get_pawn_moves(board, piece_colour, row, col)
    elif piece_type == 'R':
        return get_rook_moves(board, piece_colour, row, col)
    else:
        print(str(piece_type) + " is not a valid piece.")

    return []

def get_valid_moves(game_state):
    """
    Get a list of all valid moves for whoever's turn it is.

    :param game_state: Dictionary representing the current game state
    :return: A list of all valid moves for whoever turn it is given the current game state
    """

    current_turn = get_turn(game_state)
    board = get_board(game_state)

    all_valid_moves = []

    for row in range(5):
        for col in range(5):
            piece = board[row][col]

            piece_str = str(piece)
            piece_type = determine_piece_type(piece_str)

            if piece_type is None:
                continue

            piece_colour = piece_str[0]

            # No valid moves if it isn't your turn
            if current_turn.value[0] != piece_colour:
                continue

            piece_moves = get_valid_moves_for_piece(board, piece_colour, row, col, piece_type)
            all_valid_moves.extend(piece_moves)

    return all_valid_moves

def get_king_moves(board, colour, row, col):
    """
    Determines all valid moves for the King piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the King
    :param col: Column index of the King piece
    :return: All valid moves the King of a certain colour at a certain position can make.
    """
    king_moves = []

    # Clamp to bounds of board
    row_min = clamp(row-1, 0, 4)
    row_max = clamp(row+1, 0, 4)
    col_min = clamp(col-1, 0, 4)
    col_max = clamp(col+1, 0, 4)

    for r in range(row_min, row_max+1):
        for c in range(col_min, col_max+1):
            if (r, c) == (row, col):
                continue

            other_piece = get_piece_at(board, r, c)
            other_piece_colour = other_piece[0]

            # Prevent capturing own piece
            if colour == other_piece_colour:
                continue

            move = ((row, col), (r, c))
            king_moves.append(move)

    return king_moves

def get_queen_moves(board, colour, row, col):
    """
    Determines all valid moves for the Queen piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the Queen
    :param col: Column index of the Queen piece
    :return: All valid moves the Queen of a certain colour at a certain position can make.
    """
    return get_bishop_moves(board, colour, row, col) + get_rook_moves(board, colour, row, col)

def get_bishop_moves(board, colour, row, col):
    """
    Determines all valid moves for the Bishop piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the Bishop
    :param col: Column index of the Bishop piece
    :return: All valid moves the Bishop of a certain colour at a certain position can make.
    """

    bishop_moves = []

    diagonal_directions = [(-1, -1),(-1, 1),(1, -1),(1, 1)]

    for current_diagonal in range(4):
        r_offset, c_offset = diagonal_directions[current_diagonal]

        for i in range(1, 5):
            new_row = row + i*r_offset
            new_col = col + i*c_offset

            # Make sure we only check within bounds
            if new_row < 0 or new_row > 4 or new_col < 0 or new_col > 4:
                break

            other_piece = get_piece_at(board, new_row, new_col)
            other_piece_colour = other_piece[0]

            # Prevent capturing own piece
            if colour == other_piece_colour:
                break

            move = ((row, col), (new_row, new_col))
            bishop_moves.append(move)

            # Stop if capturing an opponent's piece
            if other_piece != ".":
                break

    return bishop_moves

def get_knight_moves(board, colour, row, col):
    """
    Determines all valid moves for the Knight piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the Knight
    :param col: Column index of the Knight piece
    :return: All valid moves the Knight of a certain colour at a certain position can make.
    """

    # All possible permutations of -1, 1, -2, 2 pairs (Only containing one +-1 and one +-2 to guarantee L shaped movement).
    relative_moves = [(-1, -2), (-1, 2), (1, -2), (1, 2), (-2, -1), (-2, 1), (2, -1), (2, 1)]

    knight_moves = []

    for current_move in range(0, 9):
        r_offset, c_offset = relative_moves[current_move - 1]
        new_row = row + r_offset
        new_col = col + c_offset

        # Make sure we only check within bounds
        if new_row < 0 or new_row > 4 or new_col < 0 or new_col > 4:
            continue

        other_piece = get_piece_at(board, new_row, new_col)
        other_piece_colour = other_piece[0]

        if colour == other_piece_colour:
            continue

        move = ((row, col), (new_row, new_col))
        knight_moves.append(move)

    return knight_moves

def get_pawn_moves(board, colour, row, col):
    """
    Determines all valid moves for the Pawn piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the Pawn
    :param col: Column index of the Pawn piece
    :return: All valid moves the Pawn of a certain colour at a certain position can make.
    """

    pawn_moves = []

    direction = -1
    if colour == "b":
        direction = 1

    for col_check in range(-1, 2):
        new_row = row + direction
        new_col = col + col_check

        # Make sure we only check within bounds
        if new_row < 0 or new_row > 4 or new_col < 0 or new_col > 4:
            continue

        other_piece = get_piece_at(board, new_row, new_col)
        other_piece_exists = len(str(other_piece)) > 1

        if other_piece_exists:
            other_piece_colour = other_piece[0]

            if colour == other_piece_colour:
                continue
            elif col_check == 0:
                continue
        elif col_check != 0:
            continue

        move = ((row, col), (new_row, new_col))
        pawn_moves.append(move)

    return pawn_moves

# Used along with Bishop moves for Queen's valid moves
def get_rook_moves(board, colour, row, col):
    """
    Determines all valid moves for the Rook piece of a certain colour at position.

    :param board: The board as a 2D list
    :param colour: The colour of the piece as a string ('w' for white, 'b' for black)
    :param row: Row index of the Rook
    :param col: Column index of the Rook piece
    :return: All valid moves the Rook of a certain colour at a certain position can make.
    """

    rook_moves = []

    orthogonal_directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1),
    ]

    for current_orthogonal in range(4):
        r_offset, c_offset = orthogonal_directions[current_orthogonal]

        for i in range(1, 5):
            new_row = row + i*r_offset
            new_col = col + i*c_offset

            # Make sure we only check within bounds
            if new_row < 0 or new_row > 4 or new_col < 0 or new_col > 4:
                break

            other_piece = get_piece_at(board, new_row, new_col)
            other_piece_colour = other_piece[0]

            # Prevent capturing own piece
            if colour == other_piece_colour:
                break

            move = ((row, col), (new_row, new_col))
            rook_moves.append(move)

            # Stop checking if there was a piece in the way
            if other_piece != ".":
                break

    return rook_moves

def get_valid_moves_for_color(game_state, player_color):
    """
    Generates all valid moves for a given player.

    :param game_state: Dictionary representing the current game state.
    :param player_color: 'w' for White, 'b' for Black.
    :return: A list of valid moves, where each move is represented as ((start_row, start_col), (end_row, end_col)).
    """
    board = get_board(game_state)
    valid_moves_for_color = []

    for row in range(5):
        for col in range(5):
            piece = board[row][col]

            if piece != "." and piece[0] == player_color:  # Check if it's the player's piece
                piece_type = determine_piece_type(piece)
                moves = get_valid_moves_for_piece(board, piece[0], row, col, piece_type)  # Fetch legal moves
                valid_moves_for_color.extend(moves)  # Add to the list

    return valid_moves_for_color

