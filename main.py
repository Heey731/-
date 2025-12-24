import sys
import os

# Add project root to sys.path to allow running from src/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from src.ui.cli import CLI
from src.ui.gui import BoardGameGUI

def main():
    """
    程序入口点。
    根据命令行参数决定启动 CLI 模式还是 GUI 模式。
    默认启动 GUI 模式。
    使用 'python src/main.py --cli' 启动命令行模式。
    """
    # 检查命令行参数以决定模式
    if len(sys.argv) > 1 and sys.argv[1] == '--cli':
        cli = CLI()
        cli.run()
    else:
        root = tk.Tk()
        app = BoardGameGUI(root)
        root.mainloop()

if __name__ == "__main__":
    main()
