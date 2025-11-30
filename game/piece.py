from enum import Enum

class PieceType(Enum):
    """
    枚举类，表示棋盘上点的状态：空、黑棋、白棋。
    """
    EMPTY = 0
    BLACK = 1
    WHITE = 2

    def __str__(self):
        """
        返回棋子的字符串表示，用于命令行显示。
        """
        if self == PieceType.BLACK:
            return "X"  # Represent Black with X
        elif self == PieceType.WHITE:
            return "O"  # Represent White with O
        return "."

    @property
    def opposite(self):
        """
        获取当前棋子的对立棋子颜色。
        """
        if self == PieceType.BLACK:
            return PieceType.WHITE
        elif self == PieceType.WHITE:
            return PieceType.BLACK
        return PieceType.EMPTY
