from src.game.piece import PieceType
import copy

class Board:
    """
    棋盘类，负责维护棋盘的网格状态。
    """
    def __init__(self, size):
        self.size = size
        # 初始化棋盘，默认全部为空
        self.grid = [[PieceType.EMPTY for _ in range(size)] for _ in range(size)]

    def is_valid_pos(self, x, y):
        """检查坐标是否在棋盘范围内"""
        return 0 <= x < self.size and 0 <= y < self.size

    def get_piece(self, x, y):
        """获取指定位置的棋子类型"""
        if self.is_valid_pos(x, y):
            return self.grid[x][y]
        return None

    def place_piece(self, x, y, piece_type):
        """在指定位置放置棋子"""
        if self.is_valid_pos(x, y):
            self.grid[x][y] = piece_type
            return True
        return False

    def remove_piece(self, x, y):
        """移除指定位置的棋子（变为空）"""
        if self.is_valid_pos(x, y):
            self.grid[x][y] = PieceType.EMPTY

    def is_full(self):
        """检查棋盘是否已满"""
        for row in self.grid:
            for piece in row:
                if piece == PieceType.EMPTY:
                    return False
        return True

    def clear(self):
        """清空棋盘"""
        self.grid = [[PieceType.EMPTY for _ in range(self.size)] for _ in range(self.size)]

    def clone(self):
        """克隆当前棋盘对象（深拷贝），用于悔棋或模拟"""
        new_board = Board(self.size)
        new_board.grid = copy.deepcopy(self.grid)
        return new_board
