import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog
import pickle
import time
from src.game.game_factory import GameFactory
from src.game.piece import PieceType
from src.game.base_game import GameState
from src.game.ai_player import AIPlayer
from src.game.account_manager import AccountManager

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
        self.master.title("Board Game Platform - Go, Gomoku & Reversi")
        self.master.geometry("1200x850")
        self.master.configure(bg="#212121") # 深灰色背景
        
        self.game = None
        self.cell_size = 35
        self.margin = 40
        self.piece_radius = 14
        self.account_manager = AccountManager()
        self.current_user = None
        self.replay_mode = False
        self.replay_step = 0
        self.replay_history = []
        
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
        self.status_var.set("Welcome! Please login or start as guest.")
        self.status_bar = tk.Label(master, textvariable=self.status_var, bd=0, relief=tk.FLAT, anchor=tk.W, font=("Arial", 12), bg="#333333", fg="#00E676", padx=10, pady=5)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # 登录弹窗
        self.show_login_dialog()

    def show_login_dialog(self):
        """显示登录/注册对话框"""
        login_window = tk.Toplevel(self.master)
        login_window.title("登录 / 注册")
        login_window.geometry("300x250")
        login_window.configure(bg="#333333")
        
        tk.Label(login_window, text="用户名:", bg="#333333", fg="white").pack(pady=(20, 5))
        username_entry = tk.Entry(login_window)
        username_entry.pack(pady=5)
        
        tk.Label(login_window, text="密码:", bg="#333333", fg="white").pack(pady=5)
        password_entry = tk.Entry(login_window, show="*")
        password_entry.pack(pady=5)
        
        def login():
            username = username_entry.get()
            password = password_entry.get()
            success, result = self.account_manager.login(username, password)
            if success:
                self.current_user = result
                self.update_user_info()
                login_window.destroy()
                messagebox.showinfo("成功", f"欢迎回来, {username}!")
            else:
                messagebox.showerror("错误", result)

        def register():
            username = username_entry.get()
            password = password_entry.get()
            if not username or not password:
                messagebox.showwarning("警告", "请输入用户名和密码。")
                return
            success, msg = self.account_manager.register(username, password)
            if success:
                messagebox.showinfo("成功", "注册成功！请登录。")
            else:
                messagebox.showerror("错误", msg)
        
        def guest():
            login_window.destroy()

        tk.Button(login_window, text="登录", command=login, bg="#00C853", fg="white").pack(pady=10, fill=tk.X, padx=20)
        tk.Button(login_window, text="注册", command=register, bg="#2962FF", fg="white").pack(pady=5, fill=tk.X, padx=20)
        tk.Button(login_window, text="游客登录", command=guest, bg="#757575", fg="white").pack(pady=5, fill=tk.X, padx=20)

    def update_user_info(self):
        if self.current_user:
            self.user_label.config(text=f"用户: {self.current_user.username}\n场次: {self.current_user.matches} | 胜场: {self.current_user.wins}")
        else:
            self.user_label.config(text="用户: 游客")

    def create_controls(self):
        """创建控制面板上的组件"""
        # 标题
        tk.Label(self.control_panel, text="棋类对战平台", font=("Impact", 28), bg="#212121", fg="#FFD700").pack(pady=(0, 10))
        
        # 用户信息
        self.user_label = tk.Label(self.control_panel, text="用户: 游客", font=("Arial", 12), bg="#212121", fg="#00E676")
        self.user_label.pack(pady=(0, 15))

        # 通用样式
        lbl_style = {"bg": "#212121", "fg": "#FFFFFF", "font": ("Arial", 12)}
        frame_style = {"bg": "#212121", "fg": "#00B0FF", "font": ("Arial", 14, "bold"), "bd": 2, "relief": tk.GROOVE}
        
        # 游戏设置组
        settings_frame = tk.LabelFrame(self.control_panel, text="游戏设置", **frame_style)
        settings_frame.pack(fill=tk.X, pady=5, ipady=2)
        
        self.game_type_var = tk.StringVar(value="gomoku")
        # 使用 Grid 布局放置单选按钮
        type_frame = tk.Frame(settings_frame, bg="#212121")
        type_frame.pack(fill=tk.X, padx=5)
        tk.Radiobutton(type_frame, text="五子棋", variable=self.game_type_var, value="gomoku", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        tk.Radiobutton(type_frame, text="围棋", variable=self.game_type_var, value="go", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        tk.Radiobutton(type_frame, text="黑白棋", variable=self.game_type_var, value="reversi", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        
        tk.Label(settings_frame, text="棋盘大小:", **lbl_style).pack(anchor=tk.W, pady=(5, 0), padx=10)
        self.size_var = tk.IntVar(value=15)
        tk.Entry(settings_frame, textvariable=self.size_var, font=("Arial", 12), bg="#424242", fg="#FFFFFF", insertbackground="white").pack(fill=tk.X, pady=2, padx=10)
        
        # AI Settings
        tk.Label(settings_frame, text="对战模式:", **lbl_style).pack(anchor=tk.W, pady=(5, 0), padx=10)
        self.mode_var = tk.StringVar(value="pvp")
        mode_frame = tk.Frame(settings_frame, bg="#212121")
        mode_frame.pack(fill=tk.X, padx=5)
        tk.Radiobutton(mode_frame, text="人人", variable=self.mode_var, value="pvp", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="人机", variable=self.mode_var, value="pvai", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="AI对战", variable=self.mode_var, value="aivai", bg="#212121", fg="#FFFFFF", selectcolor="#424242", font=("Arial", 10), activebackground="#212121", activeforeground="#FFFFFF").pack(side=tk.LEFT)
        
        tk.Label(settings_frame, text="AI 难度:", **lbl_style).pack(anchor=tk.W, pady=(2, 0), padx=10)
        self.difficulty_var = tk.StringVar(value="Easy")
        tk.OptionMenu(settings_frame, self.difficulty_var, "Easy", "Medium", "Hard").pack(fill=tk.X, padx=10, pady=2)

        tk.Button(settings_frame, text="开始新游戏", command=self.start_game, bg="#00C853", fg="white", font=("Arial", 12, "bold"), height=1, relief=tk.FLAT, activebackground="#009624", activeforeground="white").pack(fill=tk.X, pady=10, padx=10)
        
        # 操作组
        actions_frame = tk.LabelFrame(self.control_panel, text="操作", **frame_style)
        actions_frame.pack(fill=tk.X, pady=5, ipady=2)
        
        btn_style = {"font": ("Arial", 10), "bg": "#2962FF", "fg": "white", "relief": tk.FLAT, "pady": 2, "activebackground": "#0039CB", "activeforeground": "white"}
        
        # 使用 Grid 布局放置操作按钮 (2列)
        actions_frame.grid_columnconfigure(0, weight=1)
        actions_frame.grid_columnconfigure(1, weight=1)
        
        tk.Button(actions_frame, text="悔棋", command=self.undo_move, **btn_style).grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(actions_frame, text="虚着", command=self.pass_turn, **btn_style).grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        tk.Button(actions_frame, text="保存", command=self.save_game, font=("Arial", 10), bg="#FF6D00", fg="white", relief=tk.FLAT, pady=2, activebackground="#E65100", activeforeground="white").grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        tk.Button(actions_frame, text="读取", command=self.load_game, font=("Arial", 10), bg="#00B8D4", fg="white", relief=tk.FLAT, pady=2, activebackground="#0091EA", activeforeground="white").grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        tk.Button(actions_frame, text="认输", command=self.resign_game, font=("Arial", 10, "bold"), bg="#D50000", fg="white", relief=tk.FLAT, pady=2, activebackground="#B71C1C", activeforeground="white").grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        # 回放控制
        self.replay_frame = tk.LabelFrame(self.control_panel, text="回放控制", **frame_style)
        self.replay_frame.pack(fill=tk.X, pady=5, ipady=2)
        
        self.btn_prev = tk.Button(self.replay_frame, text="< 上一步", command=self.replay_prev, state=tk.DISABLED, **btn_style)
        self.btn_prev.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)
        
        self.btn_next = tk.Button(self.replay_frame, text="下一步 >", command=self.replay_next, state=tk.DISABLED, **btn_style)
        self.btn_next.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=5)
        
        # 信息组
        self.info_frame = tk.LabelFrame(self.control_panel, text="状态", **frame_style)
        self.info_frame.pack(fill=tk.X, pady=5, ipady=2)
        self.turn_label = tk.Label(self.info_frame, text="回合: -", font=("Arial", 14, "bold"), bg="#212121", fg="#FFD700")
        self.turn_label.pack(expand=True, fill=tk.BOTH, pady=5)

    def save_game(self):
        """保存游戏状态到文件"""
        if not self.game:
            messagebox.showwarning("警告", "没有正在进行的游戏。")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".pkl",
            filetypes=[("Pickle Files", "*.pkl"), ("All Files", "*.*")],
            title="保存游戏"
        )
        if filename:
            try:
                # 保存时关联当前用户
                save_data = {
                    "game": self.game,
                    "user": self.current_user.username if self.current_user else "Guest",
                    "timestamp": time.time()
                }
                with open(filename, 'wb') as f:
                    pickle.dump(save_data, f)
                messagebox.showinfo("成功", f"游戏已保存到 {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {e}")

    def load_game(self):
        """从文件加载游戏状态"""
        filename = filedialog.askopenfilename(
            filetypes=[("Pickle Files", "*.pkl"), ("All Files", "*.*")],
            title="读取存档"
        )
        if filename:
            try:
                with open(filename, 'rb') as f:
                    data = pickle.load(f)
                    
                # 兼容旧版本存档（直接存储 game 对象）
                if isinstance(data, dict) and "game" in data:
                    self.game = data["game"]
                    user = data.get("user", "Unknown")
                    self.update_game_info(f"游戏已加载。玩家: {user}")
                else:
                    self.game = data
                    self.update_game_info("游戏已加载 (旧版存档)。")

                # 询问是否进入回放模式
                if messagebox.askyesno("回放", "是否进入回放模式？"):
                    self.enter_replay_mode()
                else:
                    self.replay_mode = False
                    self.btn_prev.config(state=tk.DISABLED)
                    self.btn_next.config(state=tk.DISABLED)
                    self.draw_board()
                    # Update turn label
                    current_player = self.game.get_current_player()
                    self.turn_label.config(text=f"回合: {current_player.name}")
            except Exception as e:
                messagebox.showerror("错误", f"加载失败: {e}")

    def enter_replay_mode(self):
        """进入回放模式"""
        self.replay_mode = True
        self.replay_history = self.game.history
        self.replay_step = 0
        
        self.btn_prev.config(state=tk.NORMAL)
        self.btn_next.config(state=tk.NORMAL)
        
        # 重置到初始状态
        if self.replay_history:
            self.restore_snapshot(self.replay_history[0])
            self.update_game_info("回放模式: 开始")
        else:
            messagebox.showinfo("提示", "没有可回放的历史记录。")
            self.replay_mode = False
            self.btn_prev.config(state=tk.DISABLED)
            self.btn_next.config(state=tk.DISABLED)

    def replay_next(self):
        """回放下一步"""
        if not self.replay_mode: return
        if self.replay_step < len(self.replay_history) - 1:
            self.replay_step += 1
            self.restore_snapshot(self.replay_history[self.replay_step])
            self.update_game_info(f"回放: 第 {self.replay_step} 步 / 共 {len(self.replay_history)-1} 步")
        else:
            self.update_game_info("回放: 结束")

    def replay_prev(self):
        """回放上一步"""
        if not self.replay_mode: return
        if self.replay_step > 0:
            self.replay_step -= 1
            self.restore_snapshot(self.replay_history[self.replay_step])
            self.update_game_info(f"回放: 第 {self.replay_step} 步 / 共 {len(self.replay_history)-1} 步")
        else:
            self.update_game_info("回放: 开始")

    def restore_snapshot(self, snapshot):
        """从快照恢复显示（不改变实际游戏对象，只用于显示）"""
        # 这里我们临时替换 self.game 的 board 和状态来绘制，
        # 但为了不破坏当前游戏对象（如果还要继续玩），最好是克隆一个 game 用于显示
        # 或者简单地，直接修改 self.game，因为回放模式通常是只读的
        self.game.board = snapshot['board']
        self.game.current_player_idx = snapshot['current_player_idx']
        self.game.state = snapshot['state']
        self.game.winner = snapshot['winner']
        self.draw_board()

    def start_game(self):
        """开始新游戏"""
        self.replay_mode = False
        self.btn_prev.config(state=tk.DISABLED)
        self.btn_next.config(state=tk.DISABLED)
        
        game_type = self.game_type_var.get()
        try:
            size = self.size_var.get()
            if not (8 <= size <= 19):
                raise ValueError
        except ValueError:
            messagebox.showerror("输入无效", "棋盘大小必须在 8 到 19 之间。")
            return

        self.game = GameFactory.create_game(game_type, size)
        
        mode = self.mode_var.get()
        if mode == "pvai":
            # Replace Player 2 with AI
            ai_player = AIPlayer("AI", PieceType.WHITE, self.difficulty_var.get())
            self.game.players[1] = ai_player
        elif mode == "aivai":
            # Replace both players with AI
            ai1 = AIPlayer("AI_Black", PieceType.BLACK, self.difficulty_var.get())
            ai2 = AIPlayer("AI_White", PieceType.WHITE, self.difficulty_var.get())
            self.game.players[0] = ai1
            self.game.players[1] = ai2

        self.game.start_game()
        
        self.draw_board()
        game_name = {"gomoku": "五子棋", "go": "围棋", "reversi": "黑白棋"}.get(game_type, game_type)
        self.update_game_info(f"游戏开始: {game_name} ({size}x{size})")
        
        # 如果是 AI vs AI，或者 AI 先手（目前默认黑先，AI是白，所以不用管）
        if mode == "aivai":
            self.master.after(500, self.check_ai_move)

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
        self.turn_label.config(text=f"回合: {current_player.name}")

    def draw_star_points(self, size):
        """绘制星位点"""
        points = []
        if size == 19:
            points = [(3,3), (3,9), (3,15), (9,3), (9,9), (9,15), (15,3), (15,9), (15,15)]
        elif size == 15:
            points = [(3,3), (3,11), (7,7), (11,3), (11,11)]
        elif size == 8: # Reversi standard
            points = [(2,2), (2,6), (6,2), (6,6)]
            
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
        if not self.game or self.game.state != GameState.PLAYING or self.replay_mode:
            return
            
        # 如果是 AI 回合，忽略点击
        if self.game.get_current_player().is_ai:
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
                
                # 检查是否轮到 AI
                if self.game.state == GameState.PLAYING and self.game.get_current_player().is_ai:
                    self.master.after(500, self.check_ai_move)
            else:
                self.update_game_info(f"无效移动: {msg}")

    def check_ai_move(self):
        """执行 AI 移动"""
        if not self.game or self.game.state != GameState.PLAYING or self.replay_mode:
            return
            
        current_player = self.game.get_current_player()
        if current_player.is_ai:
            self.update_game_info(f"AI ({current_player.difficulty}) 正在思考...")
            self.master.update()
            
            move = current_player.get_move(self.game)
            if move:
                x, y = move
                # 处理 Pass
                if x == -1 and y == -1:
                    success, msg = self.game.make_move(-1, -1)
                else:
                    success, msg = self.game.make_move(x, y)
                
                if success:
                    self.draw_board()
                    self.update_game_info(msg)
                    self.check_game_over()
                    
                    # 如果是 AI vs AI，继续
                    if self.game.state == GameState.PLAYING and self.game.get_current_player().is_ai:
                         self.master.after(500, self.check_ai_move)
                else:
                    print(f"AI tried invalid move: {x}, {y} - {msg}")
            else:
                 # AI 无法落子，视为 Pass 或认输
                 if self.game.get_game_type() == "Go" or self.game.get_game_type() == "Reversi":
                     self.game.make_move(-1, -1) # Pass
                     self.draw_board()
                     self.update_game_info("AI 虚着/停一手。")
                     self.check_game_over()
                     # 继续检查
                     if self.game.state == GameState.PLAYING and self.game.get_current_player().is_ai:
                         self.master.after(500, self.check_ai_move)
                 else:
                     pass

    def undo_move(self):
        """悔棋操作"""
        if self.game and self.game.undo():
            self.draw_board()
            self.update_game_info("悔棋成功。")

    def pass_turn(self):
        """虚着操作（仅围棋/黑白棋）"""
        if self.game:
            if self.game.get_game_type() == "Gomoku":
                messagebox.showinfo("提示", "五子棋不能虚着。")
                return
            success, msg = self.game.make_move(-1, -1)
            if success:
                self.update_game_info(f"虚着/停一手。 {msg}")
                self.check_game_over()
                # 如果 Pass 后轮到 AI
                if self.game.state == GameState.PLAYING and self.game.get_current_player().is_ai:
                    self.master.after(500, self.check_ai_move)

    def resign_game(self):
        """认输操作"""
        if self.game and self.game.state == GameState.PLAYING:
            if messagebox.askyesno("认输", "确定要认输吗？"):
                self.game.resign()
                self.draw_board()
                self.check_game_over()

    def check_game_over(self):
        """检查游戏是否结束"""
        if self.game.state == GameState.FINISHED:
            winner_text = self.game.winner.name if self.game.winner else "平局"
            messagebox.showinfo("游戏结束", f"游戏结束！获胜者: {winner_text}")
            self.update_game_info(f"游戏结束。获胜者: {winner_text}")
            
            # 更新战绩
            if self.current_user and not self.replay_mode:
                is_win = (self.game.winner and self.game.winner.name == "Player 1") # 假设玩家总是 Player 1
                # 如果是 AI vs AI，不记录战绩
                if self.mode_var.get() != "aivai":
                    self.account_manager.update_stats(self.current_user.username, is_win)
                    self.update_user_info()

    def update_game_info(self, msg):
        """更新状态栏信息"""
        self.status_var.set(msg)
