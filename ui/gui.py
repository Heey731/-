import tkinter as tk
from tkinter import messagebox, filedialog
import pickle
from src.game.game_factory import GameFactory
from src.game.piece import PieceType
from src.game.base_game import GameState

class BoardGameGUI:
    """
    图形用户界面类，使用 Tkinter 实现。
    负责显示游戏界面、处理用户输入、与游戏逻辑交互。
    """
    def __init__(self, master):
        """
        初始化 GUI 界面。
        :param master: Tkinter root window
        """
        self.master = master
        self.master.title("Board Game Platform - Go & Gomoku")
        self.master.geometry("1000x800")
        self.master.configure(bg="#212121") # 深灰色背景
        
        self.game = None
        self.cell_size = 35
        self.margin = 40
        self.piece_radius = 14
        
        # 主容器
        self.main_container = tk.Frame(master, bg="#212121")
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 左侧：控制面板
        self.control_panel = tk.Frame(self.main_container, width=300, bg="#212121")
        self.control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        # 右侧：棋盘区域
        self.canvas_frame = tk.Frame(self.main_container, bg="#424242", bd=5, relief=tk.FLAT)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, width=600, height=600, bg="#E3C08D", highlightthickness=0) # 木色棋盘
        self.canvas.pack(anchor=tk.CENTER, expand=True, padx=5, pady=5)
        self.canvas.bind("<Button-1>", self.on_board_click)
        
        self.create_controls()
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("Welcome! Please select a game type and start.")
        self.status_bar = tk.Label(master, textvariable=self.status_var, bd=0, relief=tk.FLAT, anchor=tk.W, font=("Arial", 12), bg="#333333", fg="#00E676", padx=10, pady=5)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_controls(self):
        """创建控制面板上的组件"""
        # 标题
        tk.Label(self.control_panel, text="Go & Gomoku", font=("Impact", 28), bg="#212121", fg="#FFD700").pack(pady=(0, 25))
        
        # 通用样式
        lbl_style = {"bg": "#212121", "fg": "#FFFFFF", "font": ("Arial", 12)}
        frame_style = {"bg": "#212121", "fg": "#00B0FF", "font": ("Arial", 14, "bold"), "bd": 2, "relief": tk.GROOVE}
        
        # 游戏设置组
        settings_frame = tk.LabelFrame(self.control_panel, text="Game Settings", **frame_style)
        settings_frame.pack(fill=tk.X, pady=10, ipady=5)
        
        self.game_type_var = tk.StringVar(value="gomoku")
        tk.Radiobutton(settings_frame, text="Gomoku", variable=self.game_type_var, value="gomoku", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 11), activebackground="#212121", activeforeground="#FFFFFF").pack(anchor=tk.W, padx=10)
        tk.Radiobutton(settings_frame, text="Go (Weiqi)", variable=self.game_type_var, value="go", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 11), activebackground="#212121", activeforeground="#FFFFFF").pack(anchor=tk.W, padx=10)
        
        tk.Label(settings_frame, text="Board Size (8-19):", **lbl_style).pack(anchor=tk.W, pady=(10, 0), padx=10)
        self.size_var = tk.IntVar(value=15)
        tk.Entry(settings_frame, textvariable=self.size_var, font=("Arial", 12), bg="#424242", fg="#FFFFFF", insertbackground="white").pack(fill=tk.X, pady=5, padx=10)
        
        tk.Button(settings_frame, text="Start New Game", command=self.start_game, bg="#00C853", fg="white", font=("Arial", 12, "bold"), height=2, relief=tk.FLAT, activebackground="#009624", activeforeground="white").pack(fill=tk.X, pady=15, padx=10)
        
        # 操作组
        actions_frame = tk.LabelFrame(self.control_panel, text="Actions", **frame_style)
        actions_frame.pack(fill=tk.X, pady=10, ipady=5)
        
        btn_style = {"font": ("Arial", 11), "bg": "#2962FF", "fg": "white", "relief": tk.FLAT, "pady": 5, "activebackground": "#0039CB", "activeforeground": "white"}
        tk.Button(actions_frame, text="Undo Move", command=self.undo_move, **btn_style).pack(fill=tk.X, pady=5, padx=10)
        tk.Button(actions_frame, text="Pass (Go Only)", command=self.pass_turn, **btn_style).pack(fill=tk.X, pady=5, padx=10)
        
        # 文件操作
        tk.Button(actions_frame, text="Save Game", command=self.save_game, font=("Arial", 11), bg="#FF6D00", fg="white", relief=tk.FLAT, pady=5, activebackground="#E65100", activeforeground="white").pack(fill=tk.X, pady=5, padx=10)
        tk.Button(actions_frame, text="Load Game", command=self.load_game, font=("Arial", 11), bg="#00B8D4", fg="white", relief=tk.FLAT, pady=5, activebackground="#0091EA", activeforeground="white").pack(fill=tk.X, pady=5, padx=10)

        tk.Button(actions_frame, text="Resign", command=self.resign_game, font=("Arial", 11, "bold"), bg="#D50000", fg="white", relief=tk.FLAT, pady=5, activebackground="#B71C1C", activeforeground="white").pack(fill=tk.X, pady=(15, 5), padx=10)
        
        # 信息组
        info_frame = tk.LabelFrame(self.control_panel, text="Status", **frame_style)
        info_frame.pack(fill=tk.X, pady=10, ipady=5)
        self.turn_label = tk.Label(info_frame, text="Turn: -", font=("Arial", 16, "bold"), bg="#212121", fg="#FFD700")
        self.turn_label.pack(anchor=tk.CENTER, pady=10)

    def save_game(self):
        """保存游戏状态到文件"""
        if not self.game:
            messagebox.showwarning("Warning", "No game started to save.")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".pkl",
            filetypes=[("Pickle Files", "*.pkl"), ("All Files", "*.*")],
            title="Save Game As"
        )
        if filename:
            try:
                with open(filename, 'wb') as f:
                    pickle.dump(self.game, f)
                messagebox.showinfo("Success", f"Game saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")

    def load_game(self):
        """从文件加载游戏状态"""
        filename = filedialog.askopenfilename(
            filetypes=[("Pickle Files", "*.pkl"), ("All Files", "*.*")],
            title="Load Game"
        )
        if filename:
            try:
                with open(filename, 'rb') as f:
                    self.game = pickle.load(f)
                self.draw_board()
                self.update_game_info("Game Loaded.")
                # Update turn label
                current_player = self.game.get_current_player()
                self.turn_label.config(text=f"Turn: {current_player.name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load: {e}")


    def start_game(self):
        """开始新游戏"""
        game_type = self.game_type_var.get()
        try:
            size = self.size_var.get()
            if not (8 <= size <= 19):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Board size must be an integer between 8 and 19.")
            return

        self.game = GameFactory.create_game(game_type, size)
        self.game.start_game()
        
        self.draw_board()
        self.update_game_info(f"Game Started: {game_type.capitalize()} ({size}x{size})")

    def draw_board(self):
        """绘制棋盘和棋子"""
        self.canvas.delete("all")
        if not self.game: return
        
        size = self.game.board.size
        
        # 计算动态单元格大小以适应画布
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # 如果画布尚未绘制（启动时），使用默认值
        if canvas_width <= 1: canvas_width = 600
        if canvas_height <= 1: canvas_height = 600
        
        min_dim = min(canvas_width, canvas_height)
        self.cell_size = (min_dim - 2 * self.margin) / (size - 1)
        self.piece_radius = self.cell_size * 0.4
        
        # 绘制网格线
        for i in range(size):
            # Horizontal lines
            y = self.margin + i * self.cell_size
            self.canvas.create_line(self.margin, y, self.margin + (size - 1) * self.cell_size, y)
            
            # Vertical lines
            x = self.margin + i * self.cell_size
            self.canvas.create_line(x, self.margin, x, self.margin + (size - 1) * self.cell_size)
            
            # Draw coordinates (optional, maybe for debug or pro feel)
            self.canvas.create_text(x, self.margin - 15, text=str(i))
            self.canvas.create_text(self.margin - 15, y, text=str(i))

        # 绘制星位 (Hoshi)
        self.draw_star_points(size)

        # 绘制棋子
        for r in range(size):
            for c in range(size):
                piece = self.game.board.get_piece(r, c)
                if piece != PieceType.EMPTY:
                    self.draw_piece(r, c, piece)
        
        # 更新回合标签
        current_player = self.game.get_current_player()
        self.turn_label.config(text=f"Turn: {current_player.name}")

    def draw_star_points(self, size):
        """绘制星位点"""
        points = []
        if size == 19:
            points = [(3,3), (3,9), (3,15), (9,3), (9,9), (9,15), (15,3), (15,9), (15,15)]
        elif size == 15:
            points = [(3,3), (3,11), (7,7), (11,3), (11,11)]
            
        for r, c in points:
            x = self.margin + c * self.cell_size
            y = self.margin + r * self.cell_size
            self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="black")

    def draw_piece(self, row, col, piece_type):
        """绘制单个棋子"""
        # row -> y coordinate, col -> x coordinate
        x = self.margin + col * self.cell_size
        y = self.margin + row * self.cell_size
        
        color = "black" if piece_type == PieceType.BLACK else "white"
        outline = "black"
        
        self.canvas.create_oval(x - self.piece_radius, y - self.piece_radius,
                                x + self.piece_radius, y + self.piece_radius,
                                fill=color, outline=outline)
        
    def on_board_click(self, event):
        """处理棋盘点击事件"""
        if not self.game or self.game.state != GameState.PLAYING:
            return
            
        # 将点击坐标转换为网格坐标
        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)
        
        if 0 <= row < self.game.board.size and 0 <= col < self.game.board.size:
            success, msg = self.game.make_move(row, col)
            if success:
                self.draw_board()
                self.update_game_info(msg)
                self.check_game_over()
            else:
                self.update_game_info(f"Invalid: {msg}")

    def undo_move(self):
        """悔棋操作"""
        if self.game and self.game.undo():
            self.draw_board()
            self.update_game_info("Undo successful.")

    def pass_turn(self):
        """虚着操作（仅围棋）"""
        if self.game:
            if self.game.get_game_type() != "Go":
                messagebox.showinfo("Info", "Pass is only available in Go.")
                return
            success, msg = self.game.make_move(-1, -1)
            if success:
                self.update_game_info(f"Pass. {msg}")
                self.check_game_over()

    def resign_game(self):
        """认输操作"""
        if self.game and self.game.state == GameState.PLAYING:
            if messagebox.askyesno("Resign", "Are you sure you want to resign?"):
                self.game.resign()
                self.draw_board()
                self.check_game_over()

    def check_game_over(self):
        """检查游戏是否结束"""
        if self.game.state == GameState.FINISHED:
            winner_text = self.game.winner.name if self.game.winner else "Draw"
            messagebox.showinfo("Game Over", f"Game Over! Winner: {winner_text}")
            self.update_game_info(f"Game Over. Winner: {winner_text}")

    def update_game_info(self, msg):
        """更新状态栏信息"""
        self.status_var.set(msg)
