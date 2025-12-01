# pages/login_page.py
"""
登入頁面
"""

import tkinter as tk
from .base_page import BasePage
from config import GUI_CONFIG


class LoginPage(BasePage):
    """登入頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self, 
            text="棒球訓練分析系統",
            font=GUI_CONFIG['title_font']
        ).pack(pady=30)
        
        # 輸入框架
        frame = tk.Frame(self)
        frame.pack(pady=20)
        
        # 帳號
        tk.Label(
            frame, 
            text="帳號:", 
            font=GUI_CONFIG['default_font']
        ).grid(row=0, column=0, padx=10, pady=10, sticky='e')
        
        self.account_entry = tk.Entry(
            frame, 
            font=GUI_CONFIG['default_font'], 
            width=25
        )
        self.account_entry.grid(row=0, column=1, padx=10, pady=10)
        self.account_entry.bind('<Return>', lambda e: self.login())
        
        # 密碼
        tk.Label(
            frame, 
            text="密碼:", 
            font=GUI_CONFIG['default_font']
        ).grid(row=1, column=0, padx=10, pady=10, sticky='e')
        
        self.password_entry = tk.Entry(
            frame, 
            font=GUI_CONFIG['default_font'], 
            width=25, 
            show="*"
        )
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # 按鈕
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame, 
            text="登入",
            command=self.login,
            font=GUI_CONFIG['default_font'],
            width=10,
            bg=colors['primary'],
            fg="white"
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            btn_frame,
            text="註冊",
            command=lambda: self.navigate_to("RegisterPage"),
            font=GUI_CONFIG['default_font'],
            width=10,
            bg=colors['secondary'],
            fg="white"
        ).pack(side=tk.LEFT, padx=10)
    
    def login(self):
        """處理登入邏輯"""
        account = self.account_entry.get().strip()
        password = self.password_entry.get().strip()
        
        # 驗證輸入
        if not account or not password:
            self.show_error("錯誤", "請輸入帳號和密碼")
            return
        
        # 驗證使用者
        user = self.db.authenticate_user(account, password)
        
        if user:
            self.controller.current_user = user
            self.show_info("成功", f"歡迎 {user['username']}!")
            self.navigate_to("HomePage")
            
            # 清空輸入框
            self.account_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
        else:
            self.show_error("錯誤", "帳號或密碼錯誤")
            self.password_entry.delete(0, tk.END)