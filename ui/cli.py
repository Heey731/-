import sys
import pickle
import os
from src.game.game_factory import GameFactory
from src.ui.display import Display
from src.game.base_game import GameState

class CLI:
    """
    命令行界面类。
    负责处理命令行输入、显示游戏状态。
    """
    def __init__(self):
        self.game = None
        self.running = True

    def run(self):
        """启动 CLI 主循环"""
        Display.print_message("Welcome to the Board Game Platform!")
        Display.print_help()
        
        while self.running:
            try:
                line = input("Player> ").strip()
                if not line: continue
                self.process_command(line)
            except KeyboardInterrupt:
                print()
                self.running = False
            except Exception as e:
                Display.print_error(f"An error occurred: {e}")

    def process_command(self, line):
        """解析并执行命令"""
        parts = line.split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd == 'exit':
            self.running = False
            Display.print_message("Goodbye!")
        elif cmd == 'help':
            Display.print_help()
        elif cmd == 'start':
            self.handle_start(args)
        elif cmd == 'load':
            self.handle_load(args)
        elif self.game:
            # 游戏相关命令
            if cmd == 'move':
                self.handle_move(args)
            elif cmd == 'pass':
                self.handle_pass()
            elif cmd == 'undo':
                self.handle_undo()
            elif cmd == 'restart':
                self.game.start_game()
                Display.print_message("Game restarted.")
                Display.print_board(self.game.board)
            elif cmd == 'resign':
                self.game.resign()
                Display.print_message(f"Game Over. Winner: {self.game.winner.name}")
            elif cmd == 'save':
                self.handle_save(args)
            else:
                Display.print_error("Unknown command.")
        else:
            Display.print_error("No game running. Use 'start' or 'load'.")

    def handle_start(self, args):
        """处理开始游戏命令"""
        if len(args) < 2:
            Display.print_error("Usage: start <type> <size>")
            return
        
        game_type = args[0]
        try:
            size = int(args[1])
            if size < 8 or size > 19:
                Display.print_error("Size must be between 8 and 19.")
                return
        except ValueError:
            Display.print_error("Size must be an integer.")
            return

        self.game = GameFactory.create_game(game_type, size)
        if self.game:
            self.game.start_game()
            Display.print_message(f"Started {game_type} game with size {size}.")
            Display.print_board(self.game.board)
        else:
            Display.print_error("Invalid game type. Choose 'go' or 'gomoku'.")

    def handle_move(self, args):
        """处理落子命令"""
        if self.game.state != GameState.PLAYING:
            Display.print_error("Game is not playing.")
            return

        if len(args) < 2:
            Display.print_error("Usage: move <x> <y>")
            return

        try:
            x = int(args[0])
            y = int(args[1])
        except ValueError:
            Display.print_error("Coordinates must be integers.")
            return

        success, msg = self.game.make_move(x, y)
        if success:
            Display.print_message(msg)
            Display.print_board(self.game.board)
            if self.game.state == GameState.FINISHED:
                if self.game.winner:
                    Display.print_message(f"Winner: {self.game.winner.name}")
                else:
                    Display.print_message("Game Draw.")
        else:
            Display.print_error(msg)

    def handle_pass(self):
        """处理虚着命令"""
        if self.game.get_game_type() != "Go":
            Display.print_error("Pass is only available in Go.")
            return
        
        success, msg = self.game.make_move(-1, -1)
        if success:
            Display.print_message(msg)
            if self.game.state == GameState.FINISHED:
                 Display.print_message(f"Winner: {self.game.winner.name}")

    def handle_undo(self):
        """处理悔棋命令"""
        if self.game.undo():
            Display.print_message("Undo successful.")
            Display.print_board(self.game.board)
        else:
            Display.print_error("Cannot undo.")

    def handle_save(self, args):
        """处理保存游戏命令"""
        if len(args) < 1:
            Display.print_error("Usage: save <filename>")
            return
        
        filename = args[0]
        try:
            with open(filename, 'wb') as f:
                pickle.dump(self.game, f)
            Display.print_message(f"Game saved to {filename}.")
        except Exception as e:
            Display.print_error(f"Failed to save: {e}")

    def handle_load(self, args):
        """处理加载游戏命令"""
        if len(args) < 1:
            Display.print_error("Usage: load <filename>")
            return
        
        filename = args[0]
        if not os.path.exists(filename):
            Display.print_error("File not found.")
            return

        try:
            with open(filename, 'rb') as f:
                self.game = pickle.load(f)
            Display.print_message(f"Game loaded from {filename}.")
            Display.print_board(self.game.board)
        except Exception as e:
            Display.print_error(f"Failed to load: {e}")
