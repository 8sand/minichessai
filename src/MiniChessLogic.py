import math
import random
import traceback

import ValidMove
from AutoMoveType import AutoMoveType
from PlayerConfig import PlayerConfig
from PlayerMode import PlayerMode
from MiniChessSkeletonCode import MiniChess
from GameOverException import GameOverException
from InMenuException import InMenuException
from Utilities import *
from outputTrace import OutputTrace
from ValidMove import get_valid_moves_for_piece
from MiniChessAI import MiniChessAI
import GameMenu

class MiniChessLogic(MiniChess):
    """
    Class representing the core logic for the Mini Chess game.
    When run alone, allows just the CLI version to be played.
    """

    def __init__(self, p1_config: PlayerConfig, p2_config: PlayerConfig):
        """
        Initializes the Mini Chess instance
        """

        super().__init__()

        self._p1_config = p1_config
        self._p2_config = p2_config

        # Check for Draw
        self.max_num_turns = 100
        self.max_unchanged_turns = 10
        self.unchanged_turns = 0
        self.last_piece_count = count_pieces(get_board(self.current_game_state))

        # Output trace
        self.max_time = 5
        self.depth_limit = 3

        self.num_moves = 0
        self.is_in_game = True
        self.has_tried_to_start_as_white_ai = False

        # AI initialization
        self.ai = MiniChessAI(p1_config, p2_config, self.depth_limit, self.max_time)

        OutputTrace(self.max_time, self.max_num_turns, p1_config, p2_config)

        # Log Initial Board
        OutputTrace.log_initial_board(get_board(self.current_game_state))

    # ------------------------------------------------------

    @property
    def player_mode_1(self):
        return self._player_mode_1

    @player_mode_1.setter
    def player_mode_1(self, mode: PlayerMode):
        self._player_mode_1 = mode

    @property
    def player_mode_2(self):
        return self._player_mode_2

    @player_mode_2.setter
    def player_mode_2(self, mode: PlayerMode):
        self._player_mode_2 = mode

    @property
    def turn(self) -> PlayerColor:
        """
        Get the player's turn
        :return: The current turn as a player colour
        """

        return PlayerColor(get_turn(self.current_game_state))

    @property
    def num_turns(self) -> int:
        """
        Calculates the number of turns that have passed

        :return: The number of turns that have passed
        """
        return math.ceil(self.num_moves / 2)

    def display_board(self, game_state):
        """
        Displays the current state of the board.
        Raises 'InMenuException' as a way to break out of the skeleton code's loop without actually
        touching the skeleton code

        :param game_state: Dictionary representing the current game state
        """

        if not game_state:
            return

        super().display_board(game_state)

        if self.num_moves == 0:
            self.try_start_as_white_ai()

    def try_show_game_over_message(self):
        """
        Attempt to show the game over message if currently in a game over
        """

        if not is_game_over(self.current_game_state):
            return

        title, message = get_game_over_message(self.current_game_state)
        print(f"{title}\n{message}")

    def make_move(self, game_state, move):
        """
        Execute a move. Moves a piece from start to end.
        Handles pawn promotion.
        Handles draw and win conditions
        Raises 'GameOverException' as a way to break out of the skeleton code's loop
        without actually modifying the skeleton code as a way to call game over


        :param game_state: Dictionary representing the current game state
        :param move: A tuple representing the move. e.g. ((1, 4), (2, 2))
        :return: The updated game state
        """

        current_turn = self.turn
        board = get_board(game_state)
        player_config = self._p1_config if current_turn == PlayerColor.WHITE  else self._p2_config

        # Increment move counter
        self.num_moves += 1

        start_row = move[0][0]
        start_col = move[0][1]
        end_row = move[1][0]
        end_col = move[1][1]

        piece = get_piece_at(board, start_row, start_col)
        captured_piece = get_piece_at(board, end_row, end_col)

        is_pawn = len(piece) > 1 and piece[1] == "p"

        updated_game_state = super().make_move(game_state, move)

        game_over_message = None

        # Draw the game when max number of turns has been reached
        if self.num_turns >= self.max_num_turns and current_turn is PlayerColor.BLACK:
            game_over_message = self.declare_draw(f"{self.max_num_turns} turns reached. The game ends in a draw.")

        # Promote pawn to queen if it reaches the end
        if is_pawn and current_turn == PlayerColor.WHITE and end_row == 0:
            set_piece_at(board, end_row, end_col, "wQ")
        elif is_pawn and current_turn == PlayerColor.BLACK and end_row == 4:
            set_piece_at(board, end_row, end_col, "bQ")
        
        if player_config.mode is PlayerMode.AI:
            OutputTrace.log_board(captured_piece, get_board(self.current_game_state), current_turn.value, self.num_turns, move, True)
        else:
            OutputTrace.log_board(captured_piece, get_board(self.current_game_state), current_turn.value, self.num_turns, move, False)
        #if player_config.mode is not PlayerMode.AI:


        # Check if opponent's king has been captured to declare this turn the winner
        if not has_king(updated_game_state, current_turn):
            game_over_message = self.declare_winner(current_turn)

        # Tracking piece count after each move & checking if
        # piece count stays the same after 10 turns:

        # Count the number of pieces after the move
        current_piece_count = count_pieces(board)

        # Check if the piece count has stayed the same
        if current_turn == PlayerColor.BLACK:
            if current_piece_count == self.last_piece_count:
                self.unchanged_turns += 1
            else:
                self.unchanged_turns = 0
                self.last_piece_count = current_piece_count

        # Declare a draw if unchanged after max unchanged turns
        if self.unchanged_turns >= self.max_unchanged_turns:
            game_over_message = self.declare_draw(f"Board hasn't changed for {self.unchanged_turns} turns. The game ends in a draw.")

        if game_over_message:
            self.display_final_state(player_config, move)

            self.current_game_state["game_over_message"] = game_over_message
            raise GameOverException

        # AI Move Handling
        next_turn = get_turn(self.current_game_state).value[0]

        if next_turn == "w" and self._p1_config.mode == PlayerMode.AI:
            self.display_board(self.current_game_state)

            move_type = AutoMoveType.ALPHA_BETA if self._p1_config.alpha_beta_enabled else AutoMoveType.MINIMAX
            self.show_cli_move_prompt(self.current_game_state)

            ai_move = self.trigger_auto_move(move_type)
            if ai_move:
                self.simulate_cli_move_input(ai_move)

        elif next_turn == "b" and self._p2_config.mode == PlayerMode.AI:
            self.display_board(self.current_game_state)

            move_type = AutoMoveType.ALPHA_BETA if self._p2_config.alpha_beta_enabled else AutoMoveType.MINIMAX
            self.show_cli_move_prompt(self.current_game_state)

            ai_move = self.trigger_auto_move(move_type)
            if ai_move:
                self.simulate_cli_move_input(ai_move)

        return updated_game_state

    def display_final_state(self, player_config, move):
        if player_config.mode is PlayerMode.AI:
            self.simulate_cli_move_input(move)

        self.display_board(self.current_game_state)

    def trigger_auto_move(self, movement_type=None):
        """
        Trigger AI movement for the current turn.
        Only executes when AI is enabled for the player.
        """

        current_turn = get_turn(self.current_game_state).value[0]
        move = None

        if self.turn == PlayerColor.WHITE:
            isAlphaBeta = self._p1_config.alpha_beta_enabled
        else:
            isAlphaBeta = self._p2_config.alpha_beta_enabled

        if current_turn == "w":
            move = self.ai.get_best_move(self.current_game_state, self.turn.value, self.num_turns, isAlphaBeta)
        elif current_turn == "b":
            move = self.ai.get_best_move(self.current_game_state, self.turn.value, self.num_turns, isAlphaBeta)

        if move:
            self.make_move(self.current_game_state, move)
            return move  # Return only the move
        else:
            return None  # Avoid returning (None, None)

    def show_cli_move_prompt(self, game_state):
        """
        Ensure that the move prompt updates correctly for the current player.
        """
        if is_game_over(game_state):
            return

        print(f"{game_state['turn'].capitalize()} to move: ", end="")

    def simulate_cli_move_input(self, move):
        print(f"\033[32m{to_chess_notation(move)}\033[0m")

    def handle_game_over(self, is_gui=False):
        """
        Handles the CLI's version of a game over
        
        :param is_gui: Whether this function is being called from its parent function
        :return: Whether the game should restart 
        """

        self.try_show_game_over_message()

        if is_gui:
            return False

        choice = input("Restart? (y/n): ").strip().lower()
        if choice == "y":
            self.is_in_game = True
            self.reset_game_state()
            return True
        else:
            print("Exiting game.")
            return False
        
        #---new stuff here---#
        alphaOnOff = input()

    def declare_winner(self, winning_color : PlayerColor):
        """
        Declare a winner. Set the title and message that will be used as a way to check game over
        
        :param winning_color: The winner represented as a player color
        :return: The title and message as a tuple
        """

        title = "GAME OVER!"
        message = f"{winning_color.value.capitalize()} won in {self.num_turns} turns!"
        OutputTrace.log_winner(winning_color.value, self.num_turns)
        return title, message

    def declare_draw(self, message):
        """
        Declare a draw.  Set the title and message that will be used as a way to check game over

        :param message: The message that should be used when printing the game over message/popup
        :return: The title and message as a tuple
        """

        OutputTrace.log_draw(message)
        title = f"Draw after {self.num_turns} turns!"
        return title, message

    def is_valid_move(self, game_state, move):
        """
        Checks whether a move is valid.

        :param game_state: Dictionary representing the current game state
        :param move: A tuple `representing the move. e.g. ((1, 4), (2, 2))
        :return: Whether the move is valid
        """

        return ValidMove.is_valid_move(game_state, move)

    def get_random_available_move(self, game_state, current_color):
        """
        Get a random move from the list of available move
        """

        valid_moves = self.valid_moves(game_state)
        if valid_moves:
            return random.choice(valid_moves)
        return None

    def get_first_available_move(self, game_state, current_color):
        """
        Get the first available move from the list of available move
        """

        valid_moves = self.valid_moves(game_state)
        if valid_moves:
            return valid_moves[0]
        return None

    

    def reset_game_state(self):
        """
        Reset the game state variables
        """

        self.current_game_state = self.init_board()
        self.num_moves = 0
        self.unchanged_turns = 0
        self.last_piece_count = count_pieces(get_board(self.current_game_state))
        self.has_tried_to_start_as_white_ai = False

    def print_player_settings(self, p1_config, p2_config):
        # Print the selected options for the game
        print(f"\nPlayer 1 is {p1_config.mode.value}" +
              (
                  f" (Alpha-Beta: {'Enabled' if p1_config.alpha_beta_enabled else 'Disabled'}, Heuristic: {p1_config.heuristic})" if p1_config.mode == PlayerMode.AI else "") +
              f".\nPlayer 2 is {p2_config.mode.value}" +
              (
                  f" (Alpha-Beta: {'Enabled' if p2_config.alpha_beta_enabled else 'Disabled'}, Heuristic: {p2_config.heuristic})" if p2_config.mode == PlayerMode.AI else "") +
              ".\n")

    def try_start_as_white_ai(self):
        if self._p1_config.mode != PlayerMode.AI:
            return

        self.show_cli_move_prompt(self.current_game_state)

        move_type = AutoMoveType.ALPHA_BETA if self._p1_config.alpha_beta_enabled else AutoMoveType.MINIMAX
        ai_move = self.trigger_auto_move(move_type)
        if ai_move:
            self.simulate_cli_move_input(ai_move)
            self.display_board(self.current_game_state)

def run_cli_game():
    """
    Run the game loop for the CLI version of the game.
    Is not called when running the GUI version. GUI version has its own CLI function.
    """

    game = None

    while True:
        try:
            p1_config = GameMenu.choose_player_settings(1)
            p2_config = GameMenu.choose_player_settings(2)

            game = MiniChessLogic(p1_config, p2_config)
            game.print_player_settings(p1_config, p2_config)

            game.play()
        except GameOverException:
            if not game.handle_game_over():
                break
        except InMenuException:
            pass

if __name__ == "__main__":
    """
    Main entry point for CLI version of the game
    """
    run_cli_game()
