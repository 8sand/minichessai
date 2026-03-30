from enum import Enum

class AutoMoveType(Enum):
    """
    Enum representing the automatic move strategies for AI

    RANDOM_AVAILABLE: The AI selects a move randomly from all available moves
    FIRST_AVAILABLE: The AI selects the first available move that it finds
    """
    RANDOM_AVAILABLE = 0
    FIRST_AVAILABLE = 1
    MINIMAX = 2
    ALPHA_BETA = 3