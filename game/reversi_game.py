from src.game.base_game import BaseGame, GameState
from src.game.piece import PieceType
import copy

class ReversiGame(BaseGame):
    """
    黑白棋 (Othello) 游戏逻辑类。
    """
    def __init__(self, board_size=8):
        super().__init__(board_size)
        # 初始化逻辑移至 start_game，确保每次开始新游戏都能重置

    def start_game(self):
        """初始化游戏状态，设置黑白棋初始布局"""
        super().start_game() # 调用基类清空棋盘和重置状态
        
        # 黑白棋初始布局：中间4个棋子
        mid = self.board_size // 2
        # 标准黑白棋初始排列：
        #   X O
        #   O X
        # (mid-1, mid-1) -> White
        # (mid-1, mid)   -> Black
        # (mid, mid-1)   -> Black
        # (mid, mid)     -> White
        
        self.board.place_piece(mid-1, mid-1, PieceType.WHITE)
        self.board.place_piece(mid-1, mid, PieceType.BLACK)
        self.board.place_piece(mid, mid-1, PieceType.BLACK)
        self.board.place_piece(mid, mid, PieceType.WHITE)
        
        # 重新保存初始状态（覆盖基类保存的空棋盘状态）
        self.history = [] 
        self.save_state()

    def get_game_type(self):
        return "Reversi"

    def make_move(self, x, y):
        """
        处理落子逻辑。
        """
        if self.state != GameState.PLAYING:
            return False, "Game is not in playing state."

        # 检查是否需要 Pass (无子可下)
        if not self.has_valid_move(self.get_current_player().piece_type):
            # 当前玩家无子可下
            self.switch_turn()
            # 检查对手是否有子可下
            if not self.has_valid_move(self.get_current_player().piece_type):
                # 双方都无子可下，游戏结束
                self.end_game()
                return True, "Both players have no moves. Game Over."
            
            self.save_state()
            return True, "No valid moves. Pass."

        if not self.board.is_valid_pos(x, y):
            return False, "Invalid position."

        if self.board.get_piece(x, y) != PieceType.EMPTY:
            return False, "Position already occupied."

        # 检查落子是否合法（必须翻转对手棋子）
        flipped_pieces = self.get_flipped_pieces(x, y, self.get_current_player().piece_type)
        if not flipped_pieces:
            return False, "Invalid move. Must flip opponent's pieces."

        # 执行落子
        current_piece = self.get_current_player().piece_type
        self.board.place_piece(x, y, current_piece)
        
        # 翻转棋子
        for fx, fy in flipped_pieces:
            self.board.place_piece(fx, fy, current_piece)

        # 检查游戏是否结束 (棋盘满 或 双方无子可下 - 后者在下回合判断)
        if self.board.is_full():
            self.end_game()
            return True, "Game Over. Board Full."
        
        # 切换回合
        self.switch_turn()
        
        # 再次检查下一位玩家是否有子可下，如果没有，再次切换（或者由前端提示Pass）
        # 按照通常逻辑，这里只切换，如果下一位没法下，他再次尝试下棋时会触发开头的 Pass 逻辑
        # 或者我们可以预判并提示。为了简化，我们让下一位玩家“尝试”下棋时触发 Pass。
        # 但如果是 AI，它需要知道自己 Pass。
        
        self.save_state()
        return True, "Move successful."

    def get_flipped_pieces(self, x, y, piece_type):
        """
        计算在 (x, y) 落子 piece_type 后会被翻转的棋子列表。
        """
        flipped = []
        opponent_piece = PieceType.BLACK if piece_type == PieceType.WHITE else PieceType.WHITE
        directions = [(-1, -1), (-1, 0), (-1, 1),
                      (0, -1),           (0, 1),
                      (1, -1),  (1, 0),  (1, 1)]

        for dx, dy in directions:
            temp_flipped = []
            nx, ny = x + dx, y + dy
            
            # 必须紧邻对手棋子
            while self.board.is_valid_pos(nx, ny) and self.board.get_piece(nx, ny) == opponent_piece:
                temp_flipped.append((nx, ny))
                nx += dx
                ny += dy
            
            # 必须以自己的棋子结尾
            if self.board.is_valid_pos(nx, ny) and self.board.get_piece(nx, ny) == piece_type:
                flipped.extend(temp_flipped)
        
        return flipped

    def has_valid_move(self, piece_type):
        """检查指定颜色的棋子是否有合法落子点"""
        for x in range(self.board_size):
            for y in range(self.board_size):
                if self.board.get_piece(x, y) == PieceType.EMPTY:
                    if self.get_flipped_pieces(x, y, piece_type):
                        return True
        return False

    def check_winner(self):
        """
        黑白棋通常在游戏结束时统计子数。
        这里只返回 None，实际胜负在 end_game 中计算。
        """
        return None

    def end_game(self):
        self.state = GameState.FINISHED
        black_count = 0
        white_count = 0
        for x in range(self.board_size):
            for y in range(self.board_size):
                p = self.board.get_piece(x, y)
                if p == PieceType.BLACK:
                    black_count += 1
                elif p == PieceType.WHITE:
                    white_count += 1
        
        if black_count > white_count:
            self.winner = self.players[0] # Black
        elif white_count > black_count:
            self.winner = self.players[1] # White
        else:
            self.winner = None # Draw
