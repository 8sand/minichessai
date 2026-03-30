from dataclasses import dataclass
from PlayerColor import PlayerColor
from PlayerMode import PlayerMode

class PlayerConfig:
    def __init__(self, color=PlayerColor.WHITE, mode=PlayerMode.HUMAN, heuristic="e0", alpha_beta_enabled=False):
        self.color = color
        self.mode = mode
        self.heuristic = heuristic
        self.alpha_beta_enabled = alpha_beta_enabled
