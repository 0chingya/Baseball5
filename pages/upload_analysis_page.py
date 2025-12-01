# pages/upload_analysis_page.py
"""
上傳分析選單頁面
提供三個主要功能的入口
"""

import tkinter as tk
from .base_page import BasePage
from config import GUI_CONFIG


class UploadAnalysisPage(BasePage):
    """上傳分析選單頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="訓練資料上傳與分析",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        # 說明文字
        description = (
            "選擇您要進行的操作:\n\n"
            "• 離線資料上傳: 上傳並分析 IMU 訓練數據\n"
            "• 球速數據上傳: 補充球速和軌跡圖片\n"
            "• 總體分析報告: 生成 AI 訓練分析報告"
        )
        
        tk.Label(
            self,
            text=description,
            font=("Arial", 11),
            justify=tk.LEFT,
            fg="gray"
        ).pack(pady=10)
        
        # 按鈕框架
        btn_frame = tk.Frame(self)
        btn_frame.pack(expand=True, pady=30)
        
        # 功能按鈕
        buttons = [
            {
                'text': '離線資料上傳',
                'page': 'OfflineDataUploadPage',
                'color': colors['primary'],
                'description': '上傳 IMU 數據並自動分析'
            },
            {
                'text': '球速數據上傳',
                'page': 'BallSpeedUploadPage',
                'color': colors['secondary'],
                'description': '補充球速和軌跡圖片'
            },
            {
                'text': '總體分析報告',
                'page': 'OverallReportPage',
                'color': colors['warning'],
                'description': '生成 AI 訓練分析'
            }
        ]
        
        for i, btn_info in enumerate(buttons):
            # 按鈕容器
            container = tk.Frame(btn_frame)
            container.pack(pady=10)
            
            # 主按鈕
            tk.Button(
                container,
                text=btn_info['text'],
                command=lambda p=btn_info['page']: self.navigate_to(p),
                font=("Arial", 14),
                width=20,
                height=2,
                bg=btn_info['color'],
                fg="white"
            ).pack()
            
            # 說明文字
            tk.Label(
                container,
                text=btn_info['description'],
                font=("Arial", 9),
                fg="gray"
            ).pack(pady=2)
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回首頁",
            command=lambda: self.navigate_to("HomePage"),
            font=("Arial", 12),
            width=15
        ).pack(pady=20)
        
        # 底部提示
        tip_text = (
            "💡 提示: 建議先上傳離線資料,再補充球速數據,\n"
            "最後使用總體分析報告功能查看完整訓練評估"
        )
        
        tk.Label(
            self,
            text=tip_text,
            font=("Arial", 9),
            fg="blue",
            justify=tk.CENTER
        ).pack(pady=10)
