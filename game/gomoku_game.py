from src.game.base_game import BaseGame, GameState
from src.game.piece import PieceType

class GomokuGame(BaseGame):
    """
    五子棋游戏逻辑类。
    实现了五子棋的规则：五子连珠判胜。
    """
    def __init__(self, board_size=15):
        super().__init__(board_size)

    def get_game_type(self):
        return "Gomoku"

    def make_move(self, x, y):
        """
        处理落子逻辑。
        :param x: 行坐标
        :param y: 列坐标
        :return: (bool, str) - (是否成功, 消息)
        """
        if self.state != GameState.PLAYING:
            return False, "Game is not in playing state."
        
        if not self.board.is_valid_pos(x, y):
            return False, "Invalid position."

        if self.board.get_piece(x, y) != PieceType.EMPTY:
            return False, "Position already occupied."

        # 落子
        self.board.place_piece(x, y, self.get_current_player().piece_type)
        
        # 检查胜负
        if self.check_winner(x, y):
            self.state = GameState.FINISHED
            self.winner = self.get_current_player()
            self.save_state()
            return True, "Move successful. Winner: " + self.winner.name
        
        # 检查平局 (棋盘满)
        if self.board.is_full():
            self.state = GameState.FINISHED
            self.winner = None # Draw
            self.save_state()
            return True, "Game Over. Draw."

        self.switch_turn()
        self.save_state()
        return True, "Move successful."

    def check_winner(self, last_x=None, last_y=None):
        """
        检查是否有玩家获胜（五子连珠）。
        优化：如果提供了最后落子位置，只检查该位置周围。
        """
        if last_x is None or last_y is None:
            return False

        piece = self.board.get_piece(last_x, last_y)
        if piece == PieceType.EMPTY:
            return False

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)] # 横向, 纵向, 对角, 反对角

        for dx, dy in directions:
            count = 1
            # 向前检查
            nx, ny = last_x + dx, last_y + dy
            while self.board.is_valid_pos(nx, ny) and self.board.get_piece(nx, ny) == piece:
                count += 1
                nx += dx
                ny += dy
            
            # 向后检查
            nx, ny = last_x - dx, last_y - dy
            while self.board.is_valid_pos(nx, ny) and self.board.get_piece(nx, ny) == piece:
                count += 1
                nx -= dx
                ny -= dy
            
            if count >= 5:
                return True
        
        return False
