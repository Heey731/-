from src.game.go_game import GoGame
from src.game.gomoku_game import GomokuGame
from src.game.reversi_game import ReversiGame

class GameFactory:
    """
    游戏工厂类，使用简单工厂模式 (Simple Factory Pattern)。
    根据传入的游戏类型字符串创建相应的游戏实例。
    """
    @staticmethod
    def create_game(game_type, size):
        """
        创建游戏实例。
        :param game_type: 游戏类型 ('go', 'gomoku', 'reversi')
        :param size: 棋盘大小
        :return: 游戏实例 或 None
        """
        if game_type.lower() == 'go':
            return GoGame(size)
        elif game_type.lower() == 'gomoku':
            return GomokuGame(size)
        elif game_type.lower() == 'reversi':
            return ReversiGame(size)
        return None
