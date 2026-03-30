import datetime
import os

from PlayerConfig import PlayerConfig
from PlayerMode import PlayerMode
from Utilities import to_chess_notation

#These global variables are used for naming the file, once received, after the game_parameter() function is called
#boolean, <b> is false if turned off, true if it is on
#this_alpha_beta = None
#seconds, <t> timeout
#this_timeout = None
#int, max number of turns
#this_max_turns = None

#play modes , person vs AI
#if AI, alpha beta true/false?
#if a player is AI, numb heuristics

#inital board config

#for each action
    # a)the name of the player (e.g. white)
    # b) the turn number (e.g. turn #1)
    # c) the action taken (e.g. move from C3 to C4)
    # d) if a player is an AI, the time for the action in seconds (e.g. time for this action: 0.05 sec)
    # e) if a player is an AI, the heuristic score of the resulting board: (e.g. heuristic score: -3)
    # f) if a player is an AI, the heuristic score of the resulting minimax/alpha-beta search: (e.g. alpha-beta
    # search score: -9)
    # g) the new configuration of the board

#This method will create the text file name, using the given parameters, then set the parameters to their global instance equivalent
#def game_parameters(alpha_beta, timeout, max_turns):

_FILEPATH = ""

class OutputTrace:
    #constructor
    def __init__(self, timeout: int, max_turns: int, p1_config: PlayerConfig, p2_config: PlayerConfig):
        #Initialize variables
        global _FILEPATH

        #self.filename = f"gameTrace-{alpha_beta}-{timeout}-{max_turns}.txt"
        self.timeout = timeout
        self.max_turns = max_turns
        self.player1 = p1_config.mode
        self.player2 = p2_config.mode
        self.p1_alpha_beta_enabled = p1_config.alpha_beta_enabled
        self.p2_alpha_beta_enabled = p2_config.alpha_beta_enabled
        self.p1_heuristic = p1_config.heuristic
        self.p2_heuristic = p2_config.heuristic

        # Save game trace file to logs directory
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        log_path = os.path.join(project_root, "logs")
        #Ensure the logs directory exists
        os.makedirs(log_path, exist_ok=True)
        file_name = f"gameTrace-{(self.p1_alpha_beta_enabled or self.p2_alpha_beta_enabled)}-{timeout}-{max_turns}.txt"
        _FILEPATH = os.path.join(log_path, file_name)

        #Create file and write the game parameters to it
        with open(_FILEPATH, "w") as f:
            f.write(f"Game Trace Log - {datetime.datetime.now()}\n")
            f.write("="*50 + "\n")
            f.write(f"Max Timeout: {self.timeout} Seconds\n")
            f.write(f"Max Turns: {self.max_turns}\n")

            f.write(f"Player 1: {self.player1.value}\n")

            if self.player1 is PlayerMode.AI:
                # if alpha_beta is true, indicate it
                f.write(f"  - Alpha-Beta: {self.p1_alpha_beta_enabled}\n")
                f.write(f"  - Heuristic: {self.p1_heuristic}\n")

            f.write(f"Player 2: {self.player2.value}\n")

            if self.player2 is PlayerMode.AI:
                f.write(f"  - Alpha-Beta: {self.p2_alpha_beta_enabled}\n")
                f.write(f"  - Heuristic: {self.p2_heuristic}\n")

            f.write("=" * 50 + "\n")

    #This method traces the initial board config to the txt file
    @staticmethod
    def log_initial_board(board):
        if _FILEPATH is None:
            raise ValueError("Error, _FILENAME not set.")

        with open(_FILEPATH, "a") as f:
            f.write("\nInitial Board State\n")
            f.write("\n")
            f.write("Player white goes first.\n")
            f.write("\n")

            for i, row in enumerate(board, start=1):
                f.write("   " + str(6-i) + "  " + ' '.join(piece.rjust(3) for piece in row) + "\n")
            
            f.write("\n")
            f.write("        A   B   C   D   E\n")
            f.write("="*50 + "\n")

    @staticmethod
    def log_board(captured_piece, current_board, turn, num_turns, move, isAI):
        current_turn_count = num_turns

        if _FILEPATH is None:
            raise ValueError("Error, _FILENAME not set.")

        with open(_FILEPATH, "a") as f:
            
            if not isAI:
                f.write("\nCurrent Board State\n")
                f.write("\n")
                f.write(f"  Player Name: {turn}\n")
                f.write(f"  Turn: {current_turn_count}\n")

            
                start, end = move
                end_row, end_col = end

                chess_notation = to_chess_notation(move)

                piece_capture_text = ""
                if captured_piece != ".":
                    piece_capture_text = f" (Captured {captured_piece})"

                start_str, end_str = chess_notation.split(" ")

                formatted_move = f"{start_str} -> {end_str}"
                f.write(f"  Move: {formatted_move}{piece_capture_text}\n")

                f.write("\n")

            #Here we would add, if either of the players are AI,
                #add the time it took to make the move in seconds (would need to add to function params)
                #add heuristic score of board
                #add heuristic score of min max/ alphabeta

            #This prints the current board after the move was made
            for i, row in enumerate(current_board, start=1):
                f.write("   " + str(6-i) + "  " + ' '.join(piece.rjust(3) for piece in row) + "\n")
            
            f.write("\n")
            f.write("        A   B   C   D   E\n")
            f.write("="*50 + "\n")

            #Here we would add the specifications from 3.2, AI related data

    @staticmethod
    def log_winner(turn, num_turns):
        if _FILEPATH is None:
            raise ValueError("Error, _FILENAME not set.")
        
        with open(_FILEPATH, "a") as f:
            f.write("GAME OVER!\n")
            f.write(f"{turn} won in {num_turns} turns!\n")
            f.write("="*50 + "\n")

    @staticmethod
    def log_draw(draw_message):
        if _FILEPATH is None:
            raise ValueError("Error, _FILENAME not set.")

        with open(_FILEPATH, "a") as f:
            f.write("GAME OVER!\n")
            f.write(f"{draw_message}\n")
            f.write("-" * 50 + "\n")

    @staticmethod
    def log_ai_move(move, move_time, heuristic_score, minimax_score, total_states, depth_states, is_alpha_beta, current_board, turn, num_turns):
        if _FILEPATH is None:
            raise ValueError("Error, _FILENAME not set.")

        with open(_FILEPATH, "a") as f:
            f.write("\nCurrent Board State\n")
            f.write("\n")
            f.write(f"  Player Name: {turn}\n")
            f.write(f"  Turn: {num_turns}\n")
        
            chess_notation = to_chess_notation(move)
            start_str, end_str = chess_notation.split(" ")
            formatted_move = f"{start_str} -> {end_str}"

            f.write(f"  AI Move: {formatted_move}\n")
            f.write(f"  Time taken: {move_time} sec\n")
            if is_alpha_beta:
                f.write(f"  Minimax/Alpha-Beta Score: {minimax_score}\n")
            else:
                f.write(f"  Heuristic Score: {heuristic_score}\n")

            f.write(f"  Cumulative States Explored: {total_states}\n")
            
            f.write("  States Explored by Depth:\n")
            
            cumulative_states = 0
            for depth, count in depth_states.items():
                cumulative_states += count
                percentage = (count / total_states) * 100
                f.write(f"    Depth {depth}: {count} states ({percentage:.1f}%)\n")

            avg_branching_factor = sum(depth_states.values()) / len(depth_states)
            f.write(f"  Average Branching Factor: {avg_branching_factor:.2f}\n")

            f.write("\n")

            # for i, row in enumerate(current_board, start=1):
            #     f.write("   " + str(6-i) + "  " + ' '.join(piece.rjust(3) for piece in row) + "\n")
            
            # f.write("\n")
            # f.write("        A   B   C   D   E\n")

            # f.write("="*50 + "\n")

    # @staticmethod
    # def get_ai_move(move, move_time, heuristic_score, minimax_score, total_states, depth_states, is_alpha_beta):
        
    #     ai_trace_output = ""

    #     chess_notation = to_chess_notation(move)
    #     start_str, end_str = chess_notation.split(" ")
    #     formatted_move = f"{start_str} -> {end_str}"
        
    #     ai_trace_output += f"  AI Move: {formatted_move}\n"
    #     ai_trace_output += f"  Time taken: {move_time} sec\n"

    #     if is_alpha_beta:
    #         ai_trace_output += f"  Minimax/Alpha-Beta Score: {minimax_score}\n"
    #     else:
    #         ai_trace_output += f"  Heuristic Score: {heuristic_score}\n"

    #     ai_trace_output += f"  Cumulative States Explored: {total_states}\n"
            
    #     ai_trace_output += "  States Explored by Depth:\n"
        
    #     cumulative_states = 0
    #     for depth, count in depth_states.items():
    #         cumulative_states += count
    #         percentage = (count / total_states) * 100
    #         ai_trace_output += f"    Depth {depth}: {count} states ({percentage:.1f}%)\n"

    #     avg_branching_factor = sum(depth_states.values()) / len(depth_states)
    #     ai_trace_output += f"  Average Branching Factor: {avg_branching_factor:.2f}\n"
    #     #ai_trace_output += "="*50 + "\n"

    #     return ai_trace_output



