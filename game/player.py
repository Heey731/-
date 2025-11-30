from src.game.piece import PieceType

class Player:
    """
    玩家类，存储玩家的名称和执棋颜色。
    """
    def __init__(self, name, piece_type):
        self.name = name
        self.piece_type = piece_type

    def __str__(self):
        return f"{self.name} ({self.piece_type})"
