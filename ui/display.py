from src.game.piece import PieceType

class Display:
    """
    CLI 显示辅助类。
    负责在终端打印棋盘、消息和帮助信息。
    """
    @staticmethod
    def print_board(board):
        """打印棋盘到终端"""
        size = board.size
        # 打印列号
        header = "   " + " ".join([f"{i:2}" for i in range(size)])
        print(header)
        
        for x in range(size):
            row_str = f"{x:2} "
            for y in range(size):
                piece = board.get_piece(x, y)
                symbol = "."
                if piece == PieceType.BLACK:
                    symbol = "X"
                elif piece == PieceType.WHITE:
                    symbol = "O"
                row_str += f" {symbol} "
            print(row_str)
    
    @staticmethod
    def print_message(msg):
        """打印系统消息"""
        print(f"[System]: {msg}")

    @staticmethod
    def print_error(msg):
        """打印错误消息"""
        print(f"[Error]: {msg}")

    @staticmethod
    def print_help():
        """打印帮助菜单"""
        print("Commands:")
        print("  start <type> <size>  - Start game (type: go/gomoku, size: 8-19)")
        print("  restart              - Restart current game")
        print("  move <x> <y>         - Place stone at x, y")
        print("  pass                 - Pass turn (Go only)")
        print("  undo                 - Undo last move")
        print("  resign               - Resign game")
        print("  save <filename>      - Save game to file")
        print("  load <filename>      - Load game from file")
        print("  help                 - Show this help")
        print("  exit                 - Exit program")
