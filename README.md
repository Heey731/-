# Board Game Platform (Phase 1)

## 简介
这是一个支持五子棋和围棋的对战平台（支持图形界面和命令行），是面向对象程序设计课程的大作业第一阶段成果。

## 环境要求
*   Python 3.6+

## 运行方法

1.  进入项目根目录。
2.  **启动图形界面 (GUI)**:
    ```bash
    python src/main.py
    ```
3.  **启动命令行界面 (CLI)**:
    ```bash
    python src/main.py --cli
    ```

## 功能指令 (CLI模式)
*   `start <type> <size>`: 开始游戏 (type: `go` 或 `gomoku`, size: 8-19)
    *   例如: `start go 19` 或 `start gomoku 15`
*   `move <x> <y>`: 落子 (坐标从0开始)
*   `pass`: 虚着 (仅围棋)
*   `undo`: 悔棋
*   `restart`: 重新开始
*   `save <filename>`: 保存进度
*   `load <filename>`: 读取进度
*   `exit`: 退出

## 目录结构
*   `src/`: 源代码
    *   `game/`: 游戏核心逻辑
    *   `ui/`: 用户界面
*   `docs/`: 文档
