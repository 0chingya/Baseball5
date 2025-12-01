# pages/home_page.py
"""
首頁
"""

import tkinter as tk
from .base_page import BasePage
from config import GUI_CONFIG


class HomePage(BasePage):
    """首頁"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="首頁",
            font=GUI_CONFIG['title_font']
        ).pack(pady=30)
        
        # 按鈕框架
        btn_frame = tk.Frame(self)
        btn_frame.pack(expand=True)
        
        # 定義功能按鈕
        buttons = [
            ("離線訓練", "OfflineTrainingPage", colors['primary']),
            ("即時測評", "RealtimePage", colors['secondary']),
            ("歷史記錄", "HistoryPage", colors['warning']),
            ("訓練資料上傳與分析", "UploadAnalysisPage", colors['accent'])
        ]
        
        # 建立按鈕 (2x2 排列)
        for i, (text, page, color) in enumerate(buttons):
            row, col = i // 2, i % 2
            tk.Button(
                btn_frame,
                text=text,
                command=lambda p=page: self.navigate_to(p),
                font=("Arial", 14),
                width=20,
                height=3,
                bg=color,
                fg="white"
            ).grid(row=row, column=col, padx=20, pady=15)
        
        # 登出按鈕
        tk.Button(
            self,
            text="登出",
            command=self.logout,
            font=("Arial", 10),
            width=10
        ).pack(pady=20)
    
    def logout(self):
        """登出"""
        self.controller.current_user = None
        self.show_info("提示", "已登出")
        self.navigate_to("LoginPage")
    
    def on_show(self):
        """頁面顯示時更新歡迎訊息"""
        user = self.get_current_user()
        if user:
            pass