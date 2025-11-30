from src.game.base_game import BaseGame, GameState
from src.game.piece import PieceType
import copy

class GoGame(BaseGame):
    """
    围棋游戏逻辑类。
    实现了围棋特有的规则：提子、自杀禁手、打劫（Ko）、数子判胜等。
    """
    def __init__(self, board_size=19):
        super().__init__(board_size)
        self.pass_count = 0
        self.captured_stones = {PieceType.BLACK: 0, PieceType.WHITE: 0}

    def get_game_type(self):
        return "Go"

    def make_move(self, x, y):
        """
        处理落子逻辑。
        :param x: 行坐标
        :param y: 列坐标
        :return: (bool, str) - (是否成功, 消息)
        """
        if self.state != GameState.PLAYING:
            return False, "Game is not in playing state."

        # 处理虚着 (Pass)
        if x == -1 and y == -1:
            self.pass_count += 1
            if self.pass_count >= 2:
                self.end_game()
                return True, "Both players passed. Game Over."
            self.switch_turn()
            self.save_state()
            return True, "Pass."
        
        self.pass_count = 0 # 有效落子重置虚着计数

        if not self.board.is_valid_pos(x, y):
            return False, "Invalid position."

        if self.board.get_piece(x, y) != PieceType.EMPTY:
            return False, "Position already occupied."

        current_piece = self.get_current_player().piece_type
        opponent_piece = current_piece.opposite

        # 1. 尝试落子
        self.board.place_piece(x, y, current_piece)

        # 2. 检查提子 (Captures)
        captured = []
        neighbors = self.get_neighbors(x, y)
        for nx, ny in neighbors:
            neighbor_piece = self.board.get_piece(nx, ny)
            if neighbor_piece == opponent_piece:
                group = self.find_group(nx, ny)
                if self.count_liberties(group) == 0:
                    captured.extend(list(group))
        
        # 移除被提走的棋子
        for cx, cy in captured:
            self.board.remove_piece(cx, cy)
        
        self.captured_stones[current_piece] += len(captured)

        # 3. 检查自杀 (Suicide)
        my_group = self.find_group(x, y)
        if self.count_liberties(my_group) == 0:
            # 撤销落子
            self.board.remove_piece(x, y)
            # 恢复被提走的棋子（如果有的话，但通常自杀意味着没有提子，除非是打劫等特殊情况，这里简化处理）
            # 如果刚才提子了，那么自己这块棋肯定有气（提走的地方就是气），所以不会进入这里。
            # 所以进入这里意味着没有提子且自己没气了。
            return False, "Suicide move is not allowed."

        # 4. 检查打劫 (Ko) - 全局同形禁手
        if self.check_ko():
             # 撤销落子并恢复被提走的棋子
            self.board.remove_piece(x, y)
            for cx, cy in captured:
                self.board.place_piece(cx, cy, opponent_piece)
            self.captured_stones[current_piece] -= len(captured)
            return False, "Ko rule violation."

        self.switch_turn()
        self.save_state()
        return True, "Move successful."

    def get_neighbors(self, x, y):
        """获取(x, y)周围的有效邻居坐标"""
        neighbors = []
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self.board.is_valid_pos(nx, ny):
                neighbors.append((nx, ny))
        return neighbors

    def find_group(self, x, y):
        """查找(x, y)所在的棋子块（相连的同色棋子）"""
        color = self.board.get_piece(x, y)
        group = set()
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in group:
                continue
            group.add((cx, cy))
            for nx, ny in self.get_neighbors(cx, cy):
                if self.board.get_piece(nx, ny) == color:
                    stack.append((nx, ny))
        return group

    def count_liberties(self, group):
        """计算棋子块的气数"""
        liberties = set()
        for x, y in group:
            for nx, ny in self.get_neighbors(x, y):
                if self.board.get_piece(nx, ny) == PieceType.EMPTY:
                    liberties.add((nx, ny))
        return len(liberties)

    def check_ko(self):
        """
        检查是否违反打劫规则（全局同形）。
        使用 Superko 规则：局面不能与之前的任何局面重复。
        """
        if len(self.history) > 0:
             current_grid = self.board.grid
             for snapshot in self.history:
                 if self.grids_equal(current_grid, snapshot['board'].grid):
                     return True
        return False

    def grids_equal(self, grid1, grid2):
        """比较两个棋盘网格是否完全相同"""
        if len(grid1) != len(grid2): return False
        for i in range(len(grid1)):
            for j in range(len(grid1[i])):
                if grid1[i][j] != grid2[i][j]:
                    return False
        return True

    def check_winner(self):
        """通常在围棋中，胜负在游戏结束时计算，或者一方认输"""
        pass

    def end_game(self):
        """结束游戏并计算胜负"""
        self.state = GameState.FINISHED
        # 计算得分
        black_score = self.calculate_score(PieceType.BLACK)
        white_score = self.calculate_score(PieceType.WHITE)
        
        # 贴目 (Komi)，通常白棋后手贴 6.5 或 7.5 目
        white_score += 6.5 

        if black_score > white_score:
            self.winner = self.players[0] # Black
        else:
            self.winner = self.players[1] # White
        
        print(f"Game Over. Black: {black_score}, White: {white_score}")

    def calculate_score(self, player_piece):
        """
        计算得分（数子法/中国规则简化版）：棋盘上子数 + 围得的空点数。
        """
        score = 0
        # 1. 数子
        for x in range(self.board.size):
            for y in range(self.board.size):
                if self.board.get_piece(x, y) == player_piece:
                    score += 1
        
        # 2. 数空 (Territory)
        # 寻找空区域，如果该区域只被 player_piece 包围，则计入得分
        visited = set()
        for x in range(self.board.size):
            for y in range(self.board.size):
                if self.board.get_piece(x, y) == PieceType.EMPTY and (x, y) not in visited:
                    territory, owners = self.flood_fill_territory(x, y, visited)
                    if len(owners) == 1 and list(owners)[0] == player_piece:
                        score += len(territory)
        return score

    def flood_fill_territory(self, start_x, start_y, visited):
        """泛洪算法寻找连通的空区域及其包围者"""
        territory = []
        owners = set()
        stack = [(start_x, start_y)]
        visited.add((start_x, start_y))
        
        while stack:
            x, y = stack.pop()
            territory.append((x, y))
            
            for nx, ny in self.get_neighbors(x, y):
                p = self.board.get_piece(nx, ny)
                if p == PieceType.EMPTY:
                    if (nx, ny) not in visited:
                        visited.add((nx, ny))
                        stack.append((nx, ny))
                else:
                    owners.add(p)
        
        return territory, owners
