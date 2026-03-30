from PlayerColor import PlayerColor
from PlayerConfig import PlayerConfig
from PlayerMode import PlayerMode

def choose_player_settings(player_number):
    """
    Have the users choose their settings before the game starts.
    """
    # Get Player's choice
    choice = input(f"Select mode for Player {player_number} (Human/AI): ").strip().lower()
    player_mode = PlayerMode.HUMAN if choice.startswith("h") else PlayerMode.AI

    alpha_beta, heuristic = False, "e0"

    if player_mode == PlayerMode.AI:
        # Get choice for AI: Alpha-beta pruning on or off
        alpha_beta = input(f"Enable Alpha-Beta pruning for Player {player_number}? (on/off): ").strip().lower() == "on"
        
        # Get choice for Heuristic: Heuristic e0, e1, or e2?
        heuristic_choice = input(f"Indicate the heuristic for Player {player_number} (e0/e1/e2): ").strip().lower()
        heuristic = heuristic_choice if heuristic_choice in ["e0", "e1", "e2"] else "e0"

    return PlayerConfig(
        PlayerColor.WHITE if player_number == 1 else PlayerColor.BLACK,
        mode=player_mode,
        heuristic=heuristic,
        alpha_beta_enabled=alpha_beta
    )