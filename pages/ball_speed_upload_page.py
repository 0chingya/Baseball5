# pages/ball_speed_upload_page.py
"""
球速數據上傳頁面
上傳球速和軌跡圖片
"""

import tkinter as tk
from datetime import datetime
from .base_page import BasePage
from config import GUI_CONFIG
from utils import IDGenerator, convert_drive_url


class BallSpeedUploadPage(BasePage):
    """球速數據上傳頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="球速數據上傳",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        # 說明文字
        info_text = (
            "請填寫以下資訊以上傳球速數據\n"
            "球速數據將與對應的訓練記錄關聯"
        )
        tk.Label(
            self,
            text=info_text,
            font=("Arial", 10),
            fg="gray",
            justify=tk.LEFT
        ).pack(pady=5)
        
        # 輸入框架
        input_frame = tk.Frame(self)
        input_frame.pack(pady=10)
        
        # 日期
        tk.Label(
            input_frame,
            text="日期:",
            font=("Arial", 11)
        ).grid(row=0, column=0, padx=5, pady=8, sticky='e')
        
        self.date_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.date_entry.insert(0, datetime.now().strftime("%Y%m%d"))
        self.date_entry.grid(row=0, column=1, padx=5, pady=8)
        
        tk.Label(
            input_frame,
            text="(格式: YYYYMMDD)",
            font=("Arial", 8),
            fg="gray"
        ).grid(row=0, column=2, padx=5, pady=8, sticky='w')
        
        # 第幾次訓練
        tk.Label(
            input_frame,
            text="第幾次訓練:",
            font=("Arial", 11)
        ).grid(row=1, column=0, padx=5, pady=8, sticky='e')
        
        self.session_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.session_entry.grid(row=1, column=1, padx=5, pady=8)
        
        # 第幾個動作
        tk.Label(
            input_frame,
            text="第幾個動作:",
            font=("Arial", 11)
        ).grid(row=2, column=0, padx=5, pady=8, sticky='e')
        
        self.action_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.action_entry.grid(row=2, column=1, padx=5, pady=8)
        
        # 第幾次揮擊
        tk.Label(
            input_frame,
            text="第幾次揮擊:",
            font=("Arial", 11)
        ).grid(row=3, column=0, padx=5, pady=8, sticky='e')
        
        self.swing_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.swing_entry.grid(row=3, column=1, padx=5, pady=8)
        
        tk.Label(
            input_frame,
            text="(0=測試, 1-5=揮擊)",
            font=("Arial", 8),
            fg="gray"
        ).grid(row=3, column=2, padx=5, pady=8, sticky='w')
        
        # 分隔線
        tk.Frame(
            input_frame,
            height=2,
            bg="lightgray"
        ).grid(row=4, column=0, columnspan=3, sticky='ew', pady=10)
        
        # 圖片網址
        tk.Label(
            input_frame,
            text="圖片網址:",
            font=("Arial", 11)
        ).grid(row=5, column=0, padx=5, pady=8, sticky='e')
        
        self.image_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.image_entry.grid(row=5, column=1, padx=5, pady=8)
        
        tk.Label(
            input_frame,
            text="(Google Drive 分享連結)",
            font=("Arial", 8),
            fg="gray"
        ).grid(row=5, column=2, padx=5, pady=8, sticky='w')
        
        # 球速
        tk.Label(
            input_frame,
            text="球速 (km/h):",
            font=("Arial", 11)
        ).grid(row=6, column=0, padx=5, pady=8, sticky='e')
        
        self.speed_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=20
        )
        self.speed_entry.grid(row=6, column=1, padx=5, pady=8)
        
        # 提示標籤
        self.hint_label = tk.Label(
            self,
            text="",
            font=("Arial", 9),
            fg="red"
        )
        self.hint_label.pack(pady=5)
        
        # 上傳按鈕
        tk.Button(
            self,
            text="上傳",
            command=self.upload_ball_data,
            font=("Arial", 12),
            width=15,
            height=2,
            bg=colors['primary'],
            fg="white"
        ).pack(pady=20)
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回",
            command=lambda: self.navigate_to("UploadAnalysisPage"),
            font=("Arial", 11),
            width=12
        ).pack(pady=10)
    
    def validate_input(self) -> tuple[bool, str]:
        """
        驗證輸入
        Returns:
            (is_valid, error_message)
        """
        date_str = self.date_entry.get().strip()
        session = self.session_entry.get().strip()
        action = self.action_entry.get().strip()
        swing = self.swing_entry.get().strip()
        image_url = self.image_entry.get().strip()
        ball_speed = self.speed_entry.get().strip()
        
        # 檢查是否填寫完整
        if not all([date_str, session, action, swing, image_url, ball_speed]):
            return False, "請填寫所有欄位"
        
        # 驗證日期格式
        if len(date_str) != 8 or not date_str.isdigit():
            return False, "日期格式錯誤,應為 YYYYMMDD"
        
        # 驗證次數
        try:
            session_num = int(session)
            action_num = int(action)
            swing_num = int(swing)
            
            if session_num <= 0 or action_num <= 0:
                return False, "訓練次數和動作次數必須大於 0"
            
            if swing_num < 0 or swing_num > 5:
                return False, "揮擊次數必須在 0-5 之間"
            
        except ValueError:
            return False, "次數必須是數字"
        
        # 驗證球速
        try:
            speed_value = float(ball_speed)
            if speed_value <= 0:
                return False, "球速必須大於 0"
            if speed_value > 200:
                return False, "球速不應超過 200 km/h,請檢查輸入"
        except ValueError:
            return False, "球速必須是數字"
        
        # 驗證URL
        if not image_url.startswith(('http://', 'https://')):
            return False, "圖片網址格式錯誤,必須以 http:// 或 https:// 開頭"
        
        return True, ""
    
    def upload_ball_data(self):
        """上傳球速數據"""
        # 清除提示
        self.hint_label.config(text="")
        
        # 驗證輸入
        is_valid, error_msg = self.validate_input()
        if not is_valid:
            self.hint_label.config(text=error_msg)
            return
        
        # 檢查登入
        if not self.get_current_user():
            self.show_error("錯誤", "請先登入")
            return
        
        date_str = self.date_entry.get().strip()
        session_num = int(self.session_entry.get().strip())
        action_num = int(self.action_entry.get().strip())
        swing_num = int(self.swing_entry.get().strip())
        image_url = self.image_entry.get().strip()
        speed_value = float(self.speed_entry.get().strip())
        
        # 轉換 Google Drive 網址格式
        converted_url = convert_drive_url(image_url)
        
        # 生成 ballID
        ball_id = IDGenerator.generate_ball_id(
            date_str, session_num, action_num, swing_num
        )
        
        # 檢查是否已存在
        existing = self.db.get_ball_record_by_id(ball_id)
        if existing:
            response = self.show_yes_no(
                "確認",
                f"該記錄已存在球速數據: {existing['ball_speed']} km/h\n\n"
                "是否要覆蓋?"
            )
            if not response:
                return
            
            # 更新現有記錄
            update_data = {
                "ball_speed": speed_value,
                "image": converted_url
            }
            success = self.db.update_ball_record(ball_id, update_data)
            action_text = "更新"
        else:
            # 建立新記錄
            user_id = self.get_user_id()
            ball_data = {
                "userID": user_id,
                "date": date_str,
                "ball_speed": speed_value,
                "image": converted_url,
                "ballID": ball_id
            }
            success = self.db.create_ball_record(ball_data)
            action_text = "上傳"
        
        if success:
            self.show_info(
                "成功",
                f"球速數據已{action_text}成功!\n\n"
                f"ballID: {ball_id}\n"
                f"球速: {speed_value} km/h"
            )
            
            # 清空輸入框
            self.clear_inputs()
        else:
            self.hint_label.config(text=f"球速數據{action_text}失敗,請稍後再試")
    
    def show_yes_no(self, title: str, message: str) -> bool:
        """顯示是/否對話框"""
        from tkinter import messagebox
        return messagebox.askyesno(title, message)
    
    def clear_inputs(self):
        """清空所有輸入框"""
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y%m%d"))
        self.session_entry.delete(0, tk.END)
        self.action_entry.delete(0, tk.END)
        self.swing_entry.delete(0, tk.END)
        self.image_entry.delete(0, tk.END)
        self.speed_entry.delete(0, tk.END)
        self.hint_label.config(text="")
    
    def on_show(self):
        """頁面顯示時重置"""
        self.clear_inputs()
        self.date_entry.focus()
