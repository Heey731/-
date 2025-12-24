from src.game.piece import PieceType

class Player:
    """
    玩家类，存储玩家的名称和执棋颜色。
    """
    def __init__(self, name, piece_type, is_ai=False, difficulty="Easy"):
        self.name = name
        self.piece_type = piece_type
        self.is_ai = is_ai
        self.difficulty = difficulty

    def __str__(self):
        return f"{self.name} ({self.piece_type}) - {'AI (' + self.difficulty + ')' if self.is_ai else 'Human'}"
