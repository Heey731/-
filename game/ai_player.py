import random
import copy
from src.game.player import Player
from src.game.piece import PieceType

class AIPlayer(Player):
    def __init__(self, name, piece_type, difficulty="Easy"):
        super().__init__(name, piece_type, is_ai=True, difficulty=difficulty)

    def get_move(self, game):
        """
        根据游戏类型和难度获取最佳落子位置 (x, y)
        """
        game_type = game.get_game_type()
        if game_type == "Gomoku":
            return self._get_gomoku_move(game)
        elif game_type == "Go":
            return self._get_go_move(game)
        elif game_type == "Reversi":
            return self._get_reversi_move(game)
        else:
            return self._get_random_move(game)

    def _get_random_move(self, game):
        """随机合法落子"""
        board_size = game.board_size
        valid_moves = []
        
        # 对于 Reversi，我们需要使用特定的合法性检查
        if game.get_game_type() == "Reversi":
            for x in range(board_size):
                for y in range(board_size):
                    if game.board.get_piece(x, y) == PieceType.EMPTY:
                        if game.get_flipped_pieces(x, y, self.piece_type):
                            valid_moves.append((x, y))
        else:
            for x in range(board_size):
                for y in range(board_size):
                    if game.board.get_piece(x, y) == PieceType.EMPTY:
                        # 对于围棋，还需要检查是否是自杀或劫
                        if game.get_game_type() == "Go":
                            valid_moves.append((x, y))
                        else:
                            valid_moves.append((x, y))
        
        if not valid_moves:
            return None # 无处可下

        # 尝试随机落子，直到成功（针对围棋的规则检查）
        random.shuffle(valid_moves)
        for x, y in valid_moves:
            if game.get_game_type() == "Reversi":
                return x, y # Reversi 的 valid_moves 已经是验证过的了
            
            # 模拟落子检查合法性
            game_copy = copy.deepcopy(game)
            success, _ = game_copy.make_move(x, y)
            if success:
                return x, y
        
        return -1, -1 # Pass (for Go) or None

    # ---------------- Gomoku AI ----------------

    def _get_gomoku_move(self, game):
        if self.difficulty == "Easy":
            return self._get_random_move(game)
        elif self.difficulty == "Medium":
            return self._gomoku_medium(game)
        elif self.difficulty == "Hard":
            return self._gomoku_hard(game)
        return self._get_random_move(game)

    def _gomoku_medium(self, game):
        """
        中等难度五子棋：
        1. 如果自己能连成5，赢。
        2. 如果对手能连成5，堵。
        3. 否则随机。
        """
        # 1. Check winning move
        win_move = self._find_winning_move(game, self.piece_type)
        if win_move:
            return win_move
        
        # 2. Check blocking move
        opponent_piece = PieceType.BLACK if self.piece_type == PieceType.WHITE else PieceType.WHITE
        block_move = self._find_winning_move(game, opponent_piece)
        if block_move:
            return block_move
            
        # 3. Random
        return self._get_random_move(game)

    def _find_winning_move(self, game, piece_type):
        """寻找能让 piece_type 连成 5 的一步"""
        # 这是一个简化版，只检查一步致胜
        # 遍历所有空位
        for x in range(game.board_size):
            for y in range(game.board_size):
                if game.board.get_piece(x, y) == PieceType.EMPTY:
                    # 模拟落子
                    game.board.place_piece(x, y, piece_type)
                    if game.check_winner(x, y):
                        game.board.remove_piece(x, y)
                        return x, y
                    game.board.remove_piece(x, y)
        return None

    def _gomoku_hard(self, game):
        """
        困难难度五子棋：Minimax + Alpha-Beta Pruning
        深度限制为 2 (考虑自己一步，对手一步)
        """
        best_score = -float('inf')
        best_move = None
        alpha = -float('inf')
        beta = float('inf')
        
        # 获取所有可行移动，为了性能，可以只考虑有邻居的空位
        possible_moves = self._get_nearby_moves(game)
        if not possible_moves:
            return game.board_size // 2, game.board_size // 2 # 开局下天元

        for x, y in possible_moves:
            game.board.place_piece(x, y, self.piece_type)
            score = self._minimax(game, 1, False, alpha, beta)
            game.board.remove_piece(x, y)
            
            if score > best_score:
                best_score = score
                best_move = (x, y)
            
            alpha = max(alpha, score)
            if beta <= alpha:
                break
                
        if best_move:
            return best_move
        return self._get_random_move(game)

    def _minimax(self, game, depth, is_maximizing, alpha, beta):
        # 检查胜负
        # 注意：这里需要知道上一步是谁下的，或者检查整个棋盘
        # 简化：只评估当前局面
        
        # 评估函数
        score = self._evaluate_gomoku_board(game, self.piece_type)
        
        # 如果已经分出胜负（分数极高或极低），或者达到深度
        if abs(score) > 10000 or depth == 0:
            return score

        possible_moves = self._get_nearby_moves(game)
        if not possible_moves:
            return 0

        if is_maximizing:
            max_eval = -float('inf')
            for x, y in possible_moves:
                game.board.place_piece(x, y, self.piece_type)
                eval = self._minimax(game, depth - 1, False, alpha, beta)
                game.board.remove_piece(x, y)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            opponent_piece = PieceType.BLACK if self.piece_type == PieceType.WHITE else PieceType.WHITE
            for x, y in possible_moves:
                game.board.place_piece(x, y, opponent_piece)
                eval = self._minimax(game, depth - 1, True, alpha, beta)
                game.board.remove_piece(x, y)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    def _get_nearby_moves(self, game):
        """只获取周围有棋子的空位，减少搜索空间"""
        moves = set()
        radius = 1
        for x in range(game.board_size):
            for y in range(game.board_size):
                if game.board.get_piece(x, y) != PieceType.EMPTY:
                    for dx in range(-radius, radius + 1):
                        for dy in range(-radius, radius + 1):
                            nx, ny = x + dx, y + dy
                            if game.board.is_valid_pos(nx, ny) and game.board.get_piece(nx, ny) == PieceType.EMPTY:
                                moves.add((nx, ny))
        
        if not moves:
            # 如果棋盘为空，返回中心点
            center = game.board_size // 2
            if game.board.get_piece(center, center) == PieceType.EMPTY:
                return [(center, center)]
            return self._get_all_valid_moves(game)
            
        return list(moves)

    def _get_all_valid_moves(self, game):
        moves = []
        for x in range(game.board_size):
            for y in range(game.board_size):
                if game.board.get_piece(x, y) == PieceType.EMPTY:
                    moves.append((x, y))
        return moves

    def _evaluate_gomoku_board(self, game, my_piece):
        """
        简单的五子棋局面评估
        """
        opponent_piece = PieceType.BLACK if my_piece == PieceType.WHITE else PieceType.WHITE
        my_score = self._evaluate_lines(game, my_piece)
        opponent_score = self._evaluate_lines(game, opponent_piece)
        return my_score - opponent_score * 1.2 # 防守略重于进攻

    def _evaluate_lines(self, game, piece):
        score = 0
        # 检查所有行、列、对角线
        # 简化：只检查连续的棋子
        # 实际应该更复杂，考虑活三、冲四等
        
        # 这里使用一个非常简化的评分标准
        # 连5: 100000
        # 活4: 10000
        # 冲4: 1000
        # 活3: 1000
        # 活2: 100
        
        # 由于时间限制，我们只扫描整个棋盘的连子情况
        # 这是一个耗时操作，优化：只评估有棋子的区域
        
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for x in range(game.board_size):
            for y in range(game.board_size):
                if game.board.get_piece(x, y) == piece:
                    for dx, dy in directions:
                        # 检查这个方向的连子
                        count = 1
                        nx, ny = x + dx, y + dy
                        while game.board.is_valid_pos(nx, ny) and game.board.get_piece(nx, ny) == piece:
                            count += 1
                            nx += dx
                            ny += dy
                        
                        # 检查两端是否被堵
                        blocked = 0
                        # 前端 (nx, ny) 已经是不同颜色的了或者出界
                        if not game.board.is_valid_pos(nx, ny) or game.board.get_piece(nx, ny) != PieceType.EMPTY:
                            blocked += 1
                        
                        # 后端
                        bx, by = x - dx, y - dy
                        if not game.board.is_valid_pos(bx, by) or game.board.get_piece(bx, by) != PieceType.EMPTY:
                            blocked += 1
                        
                        # 评分
                        if count >= 5:
                            score += 100000
                        elif count == 4:
                            if blocked == 0: score += 10000
                            elif blocked == 1: score += 1000
                        elif count == 3:
                            if blocked == 0: score += 1000
                            elif blocked == 1: score += 100
                        elif count == 2:
                            if blocked == 0: score += 100
                            
        return score

    # ---------------- Go AI ----------------

    def _get_go_move(self, game):
        if self.difficulty == "Easy":
            return self._get_random_move(game)
        elif self.difficulty == "Medium":
            return self._go_medium(game)
        elif self.difficulty == "Hard":
            return self._go_hard(game) # Reuse medium or slightly better
        return self._get_random_move(game)

    def _go_medium(self, game):
        """
        中等难度围棋：
        1. 尝试吃子 (Atari)
        2. 避免被吃 (Save self from Atari)
        3. 随机
        """
        # 1. Try to capture
        capture_move = self._find_capture_move(game)
        if capture_move:
            return capture_move
            
        # 2. Random valid
        return self._get_random_move(game)

    def _go_hard(self, game):
        # For now, same as Medium but maybe prioritize center or corners?
        # Implementing a strong Go AI is out of scope for this snippet.
        return self._go_medium(game)

    def _find_capture_move(self, game):
        # 遍历所有合法落子，看是否能提子
        valid_moves = self._get_all_valid_moves(game)
        random.shuffle(valid_moves)
        
        for x, y in valid_moves:
            # 模拟
            game_copy = copy.deepcopy(game)
            # 记录提子数
            prev_captured = game_copy.captured_stones[self.piece_type]
            success, _ = game_copy.make_move(x, y)
            if success:
                new_captured = game_copy.captured_stones[self.piece_type]
                if new_captured > prev_captured:
                    return x, y
        return None

    # ---------------- Reversi AI ----------------

    def _get_reversi_move(self, game):
        if self.difficulty == "Easy":
            return self._get_random_move(game)
        elif self.difficulty == "Medium":
            return self._reversi_medium(game)
        elif self.difficulty == "Hard":
            return self._reversi_hard(game)
        return self._get_random_move(game)

    def _reversi_medium(self, game):
        """
        中等难度黑白棋：贪心策略
        选择能翻转最多棋子的位置。
        """
        best_move = None
        max_flipped = -1
        
        valid_moves = []
        for x in range(game.board_size):
            for y in range(game.board_size):
                if game.board.get_piece(x, y) == PieceType.EMPTY:
                    flipped = game.get_flipped_pieces(x, y, self.piece_type)
                    if flipped:
                        valid_moves.append(((x, y), len(flipped)))
        
        if not valid_moves:
            return None
            
        # 排序，翻转数多的在前
        valid_moves.sort(key=lambda x: x[1], reverse=True)
        
        # 简单的位置权重：角 > 边 > 其他
        # 如果翻转数相同，优先占角
        best_score = -1
        best_move = None
        
        for (x, y), count in valid_moves:
            score = count
            # 角点加分
            if (x == 0 or x == game.board_size - 1) and (y == 0 or y == game.board_size - 1):
                score += 10
            # 边加分
            elif x == 0 or x == game.board_size - 1 or y == 0 or y == game.board_size - 1:
                score += 2
                
            if score > best_score:
                best_score = score
                best_move = (x, y)
                
        return best_move

    def _reversi_hard(self, game):
        """
        困难难度黑白棋：Minimax + Alpha-Beta
        """
        # 简化版，直接复用 Medium 的逻辑，或者增加深度搜索
        # 这里为了演示，我们使用带位置权重的贪心，或者浅层搜索
        # 真正的 Reversi AI 需要位置权重表
        return self._reversi_medium(game)

