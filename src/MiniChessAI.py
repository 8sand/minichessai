import copy
import sys
import time
from Heuristics import Heuristics
from PlayerConfig import PlayerConfig
from outputTrace import OutputTrace
from Utilities import *
from ValidMove import get_valid_moves, get_valid_moves_for_color
from Utilities import get_board, get_turn, get_piece_at, is_game_over

class MiniChessAI:
    def __init__(self, p1_config: PlayerConfig, p2_config: PlayerConfig, depth_limit=3, max_time=5):
        """
        Initializes the AI.
        :param logic: Reference to MiniChessLogic instance to interact with game state.
        :param depth_limit: Search depth for Minimax.
        """

        self.use_demo_2_heuristics = True

        self.depth = depth_limit
        self.max_time = max_time
        self.p1_config = p1_config
        self.p2_config = p2_config

        # Track number of states explored and states per depth
        self.states_explored = 0
        self.depth_states = {}

    def get_best_move(self, game_state, current_turn, num_turns, isAlphaBeta):
        """
        Determines the best move using Minimax and time constraint.
        :param game_state: The current game state.
        :param max_time: The maximum time to spend searching for a move.
        :return: The best move found by Minimax within time constraint.
        """

        start_time = time.time()
        best_move = None
        best_score = None
        depth = 1


        #Reset state tracking
        self.states_explored = 0
        self.depth_states = {}

        #Iterative deepening while respecting the time limit
        while time.time() - start_time < self.max_time:
            #Prevent excessive depth growth
            if depth > self.depth:  
                break
            # move = second index (index 1) of the minimax returned tuple
            best_score, move = self.minimax(game_state, depth, -sys.maxsize, sys.maxsize, True, isAlphaBeta)
            if move:
                best_move = move
            depth += 1

        end_time = time.time()
        move_time = round(end_time - start_time, 2)
        heuristic_score = self.generate_state_score(game_state)

        if self.p1_config.alpha_beta_enabled:
            OutputTrace.log_ai_move(best_move, move_time, heuristic_score, best_score, self.states_explored, self.depth_states, True, get_board(game_state), current_turn, num_turns)
        # elif self.p2_config.alpha_beta_enabled:
        #     OutputTrace.log_ai_move(best_move, move_time, heuristic_score, best_score, self.states_explored, self.depth_states, True)
        else:
            OutputTrace.log_ai_move(best_move, move_time, heuristic_score, best_score, self.states_explored, self.depth_states, False, get_board(game_state), current_turn, num_turns)

        return best_move
    
        #_, best_move = self.minimax(game_state, 0, -sys.maxsize, sys.maxsize, is_maximizing=True)
        #return best_move

    def minimax(self, game_state, depth, alpha, beta, is_maximizing, isAlphaBeta):
        """
        Minimax algorithm with alpha beta pruning. 
        Depth starts at 1 and is incremented until depth_limit is reached
        Tracks the number of states explored and states per depth
        :param game_state: The current game state.
        :param depth: The current depth of the search.
        :param alpha: The alpha value for alpha beta pruning.
        :param beta: The beta value for alpha beta pruning.
        :param is_maximizing: Boolean indicating if it's maximizing player's turn.
        Returns tuple: (score, best_move)
        """

        # Ensure depth does not exceed allowed limit
        if depth >= self.depth:
            return self.generate_state_score(game_state), None

        #Tracks the number of states explored at each depth
        if depth not in self.depth_states:
            self.depth_states[depth] = 0
        self.depth_states[depth] += 1
        self.states_explored += 1

        #Base case: return heuristic score if max depth or game over
        if depth >= self.depth or not get_valid_moves(game_state) or not has_king(game_state, get_turn(game_state)):
         # We've reached the maximum depth, return the heuristic
            return self.generate_state_score(game_state), None
 
        best_move = None
        valid_moves = get_valid_moves(game_state)

        if not valid_moves:
            print("Error: No valid moves found. This shouldn't happen in mini chess.")
            return self.generate_state_score(game_state), None

        if is_maximizing:
            max_score = -sys.maxsize
            for move in valid_moves:
                new_state = simulate_move(game_state, move)
                score_check, _ = self.minimax(new_state, depth + 1, alpha, beta, False, isAlphaBeta)  # Now depth increases
                if score_check > max_score:
                    max_score = score_check
                    best_move = move
                #if alpha is true run this code else skip?
                alpha = max(alpha, score_check)
                if beta <= alpha and isAlphaBeta: #AND IF ALPHABETA IS TURNED ON *********************
                    break  # Alpha-beta pruning
            
            return max_score, best_move
        else:
            # Minimizing player
            min_score = sys.maxsize
            for move in valid_moves:
                new_state = simulate_move(game_state, move)
                score_check, unused_best_score = self.minimax(new_state, depth + 1, alpha, beta, True, isAlphaBeta)
                if score_check < min_score:
                    min_score = score_check
                    best_move = move
                beta = min(beta, score_check)
                if beta <= alpha and isAlphaBeta:
                    break  # Alpha-beta pruning
            return min_score, best_move

    def heuristic_e0(self, game_state):
        board = get_board(game_state)
        turn = get_turn(game_state)

        piece_weights = {'p': 1, 'B': 3, 'N': 3, 'Q': 9, 'K': 999}

        score = 0

        for row in board:
            for piece in row:
                if piece == ".":
                    continue

                piece_value = piece_weights.get(piece[1], 0)
                if piece[0] == turn:
                    score += piece_value
                else:
                    # Minimizing player (black)
                    score -= piece_value

        return score
    
    def heuristic_e1(self, game_state):
        """
        Heuristic function for placing value on pieces and their positions. The middle of the board is weighted higher than the edges.
        """
            
        board = get_board(game_state)
        turn = get_turn(game_state)

        piece_weights = {'p': 1, 'B': 3, 'N': 3, 'Q': 9, 'K': 999}

        score = 0

        #Higher value for controlling the center
        position_weights = [
            [0, 0.5, 1, 0.5, 0],
            [0.5, 1, 2, 1, 0.5],
            [1, 2, 3, 2, 1],
            [0.5, 1, 2, 1, 0.5],
            [0, 0.5, 1, 0.5, 0]
        ]  

        for r in range(5):
            for c in range(5):
                piece = board[r][c]
                if piece == ".":
                    continue

                base_value = piece_weights.get(piece[1], 0)
                pos_bonus = position_weights[r][c]
                if piece[0] == turn:
                    score += base_value + pos_bonus
                else:
                    score -= base_value + pos_bonus
        
        return score

    def heuristic_e2(self, game_state):
        """
        Heuristic function that focuses entirely on king safety. We avoid state where our king is captured or is threatened.
        """

        board = get_board(game_state)
        turn = get_turn(game_state).value[0]
        opponent = "b" if turn == "w" else "w"

        # Find our king
        king_pos = None
        for r in range(5):
            for c in range(5):
                piece = board[r][c]
                if piece == turn + "K":
                    king_pos = (r, c)
                    break
            if king_pos:
                break

        # Our king is already dead. This is as bad as it gets.
        if not king_pos:
            return -1000000

        # We simulate our opponent's next turn and figure out if they'll be able to capture our king.
        enemy_moves = get_valid_moves_for_color(game_state, opponent)
        for move in enemy_moves:
            if move[1] == king_pos:
                return -10

        # Our king is safe!
        return 10

    def generate_state_score(self, game_state):
        """
        Determine the heuristic value for this board state.

        """
        turn = get_turn(game_state)

        # Determine which heuristic to use based on the player's settings
        if turn == "w":
            heuristic_choice = self.p1_config.heuristic
        else:
            heuristic_choice = self.p2_config.heuristic

        # Select the appropriate heuristic function
        if heuristic_choice == "e0":
            return self.heuristic_e0(game_state)
        elif heuristic_choice == "e1":
            return self.heuristic_e1(game_state)
        elif heuristic_choice == "e2":
            return self.heuristic_e2(game_state)
        else:
            print(f"Invalid heuristic, default to E0.")
            return self.heuristic_e0(game_state)
















