# pages/offline_training_page.py
"""
離線訓練頁面
此功能待實作
"""

import tkinter as tk
from .base_page import BasePage
from config import GUI_CONFIG


class OfflineTrainingPage(BasePage):
    """離線訓練頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        # 標題
        tk.Label(
            self,
            text="離線訓練",
            font=("Arial", 20, "bold")
        ).pack(pady=30)
        
        # 說明文字
        description = (
            "此功能將提供離線訓練模式\n\n"
            "規劃功能:\n"
            "• 離線記錄訓練數據\n"
            "• 本地數據分析\n"
            "• 批次上傳功能\n\n"
            "目前此功能正在開發中..."
        )
        
        tk.Label(
            self,
            text=description,
            font=("Arial", 12),
            justify=tk.LEFT,
            fg="gray"
        ).pack(pady=20)
        
        # 佔位圖示
        tk.Label(
            self,
            text="🚧",
            font=("Arial", 60)
        ).pack(pady=30)
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回首頁",
            command=lambda: self.navigate_to("HomePage"),
            font=("Arial", 12),
            width=15
        ).pack(pady=20)


# pages/realtime_page.py
"""
即時測評頁面
此功能待實作
"""

import tkinter as tk
from .base_page import BasePage
from config import GUI_CONFIG


class RealtimePage(BasePage):
    """即時測評頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="即時測評",
            font=("Arial", 20, "bold")
        ).pack(pady=30)
        
        # 說明文字
        description = (
            "此功能將提供即時訓練測評\n\n"
            "規劃功能:\n"
            "• 即時連接 IMU 感測器\n"
            "• 實時顯示訓練數據\n"
            "• 即時動作分析\n"
            "• 即時反饋建議\n\n"
            "目前此功能正在開發中..."
        )
        
        tk.Label(
            self,
            text=description,
            font=("Arial", 12),
            justify=tk.LEFT,
            fg="gray"
        ).pack(pady=20)
        
        # 佔位圖示
        tk.Label(
            self,
            text="⚡",
            font=("Arial", 60)
        ).pack(pady=30)
        
        # 開發提示
        tk.Label(
            self,
            text="需要硬體設備支援",
            font=("Arial", 10),
            fg=colors['warning']
        ).pack(pady=5)
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回首頁",
            command=lambda: self.navigate_to("HomePage"),
            font=("Arial", 12),
            width=15
        ).pack(pady=20)