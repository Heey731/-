from abc import ABC, abstractmethod
from src.game.board import Board
from src.game.piece import PieceType
from src.game.player import Player
import copy

class GameState:
    """游戏状态常量"""
    PLAYING = "PLAYING"
    FINISHED = "FINISHED"

class BaseGame(ABC):
    """
    游戏基类，定义了游戏的通用流程和数据结构。
    使用了模板方法模式 (Template Method Pattern)。
    """
    def __init__(self, board_size=15):
        self.board_size = board_size
        self.board = Board(board_size)
        self.current_player_idx = 0
        self.players = [
            Player("Player 1", PieceType.BLACK),
            Player("Player 2", PieceType.WHITE)
        ]
        self.state = GameState.PLAYING
        self.winner = None
        self.history = []  # 用于悔棋功能的历史记录栈

    def start_game(self):
        """初始化游戏状态"""
        self.board.clear()
        self.current_player_idx = 0
        self.state = GameState.PLAYING
        self.winner = None
        self.history = []
        self.save_state()

    def get_current_player(self):
        """获取当前执棋玩家"""
        return self.players[self.current_player_idx]

    def switch_turn(self):
        """切换执棋方"""
        self.current_player_idx = 1 - self.current_player_idx

    def save_state(self):
        """
        保存当前游戏状态的快照（备忘录模式）。
        """
        snapshot = {
            'board': self.board.clone(),
            'current_player_idx': self.current_player_idx,
            'state': self.state,
            'winner': self.winner
        }
        self.history.append(snapshot)

    def undo(self):
        """
        悔棋操作：弹出当前状态，恢复到上一个状态。
        """
        if len(self.history) > 1:
            self.history.pop() # 移除当前状态
            snapshot = self.history[-1]
            self.board = snapshot['board']
            self.current_player_idx = snapshot['current_player_idx']
            self.state = snapshot['state']
            self.winner = snapshot['winner']
            return True
        return False

    @abstractmethod
    def make_move(self, x, y):
        """抽象方法：处理落子逻辑，由子类实现"""
        pass

    @abstractmethod
    def check_winner(self):
        """抽象方法：检查胜负，由子类实现"""
        pass
    
    @abstractmethod
    def get_game_type(self):
        """抽象方法：获取游戏类型名称"""
        pass

    def resign(self):
        """认输操作"""
        self.state = GameState.FINISHED
        # 对手获胜
        self.winner = self.players[1 - self.current_player_idx]
