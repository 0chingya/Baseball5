# pages/detail_page.py
"""
詳細資料頁面
顯示單筆訓練記錄的詳細信息,包括球速和軌跡圖
"""

import tkinter as tk
from tkinter import scrolledtext
import threading
from .base_page import BasePage
from config import GUI_CONFIG, get_swing_name
from utils import IDGenerator, load_image_from_url


class DetailPage(BasePage):
    """詳細資料頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.current_image = None  # 保存圖片引用防止被垃圾回收
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        # 建立可滾動的主框架
        canvas = tk.Canvas(self)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 標題
        tk.Label(
            self.scrollable_frame,
            text="詳細資料",
            font=("Arial", 20, "bold")
        ).pack(pady=15)
        
        # 文字資訊區域
        self.info_text = scrolledtext.ScrolledText(
            self.scrollable_frame,
            height=15,
            font=("Consolas", 10),
            wrap=tk.WORD
        )
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 圖片顯示區域
        image_container = tk.Frame(
            self.scrollable_frame,
            relief=tk.RIDGE,
            borderwidth=2
        )
        image_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(
            image_container,
            text="球的飛行軌跡圖",
            font=("Arial", 12, "bold")
        ).pack(pady=5)
        
        self.image_label = tk.Label(
            image_container,
            text="",
            font=("Arial", 11)
        )
        self.image_label.pack(pady=10)
        
        # 載入狀態標籤
        self.loading_label = tk.Label(
            image_container,
            text="",
            font=("Arial", 9),
            fg="gray"
        )
        self.loading_label.pack(pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回歷史記錄",
            command=lambda: self.navigate_to("HistoryPage"),
            font=("Arial", 11),
            width=15
        ).pack(pady=10)
    
    def load_record(self, record_id: str):
        """
        載入記錄詳情
        Args:
            record_id: 記錄ID
        """
        # 清空顯示
        self.info_text.delete("1.0", tk.END)
        self.image_label.config(image='', text='')
        self.loading_label.config(text='')
        self.current_image = None
        
        # 查詢記錄
        record = self.db.get_record_by_id(record_id)
        if not record:
            self.info_text.insert(tk.END, "找不到該筆記錄")
            return
        
        # 解析 recordID
        try:
            parsed = IDGenerator.parse_record_id(record_id)
            date_formatted = parsed['date']
            session = parsed['session']
            action = parsed['action']
            swing = parsed['swing']
            
            swing_desc = get_swing_name(swing)
            training_info = f"第{session}次的第{action}個動作-{swing_desc}"
            
        except Exception as e:
            self.info_text.insert(tk.END, f"記錄ID解析失敗: {str(e)}")
            return
        
        # 查詢對應的球速資料
        ball_id = IDGenerator.generate_ball_id(
            parsed['date_raw'], session, action, swing
        )
        ball_record = self.db.get_ball_record_by_id(ball_id)
        
        # 顯示詳細資訊
        detail_text = self._format_detail_text(
            date_formatted, training_info, record_id, record, ball_record
        )
        
        self.info_text.insert(tk.END, detail_text)
        
        # 載入圖片(如果有)
        if ball_record:
            image_url = ball_record['image']
            self.load_and_display_image(image_url)
        else:
            self.image_label.config(text="此記錄尚未上傳球軌跡圖片")
    
    def _format_detail_text(self, date: str, training_info: str,
                           record_id: str, record: dict,
                           ball_record: dict = None) -> str:
        """格式化詳細資訊文字"""
        
        text = f"""
{'=' * 60}
詳細訓練記錄
{'=' * 60}

日期: {date}
訓練資訊: {training_info}
記錄ID: {record_id}
記錄時間: {record.get('time', 'N/A')}

{'=' * 60}
加速度數據
{'=' * 60}
平均加速度: {record['avg_acceleration']} m/s²
最大加速度: {record['max_acceleration']} m/s²

{'=' * 60}
速度數據
{'=' * 60}
平均速度: {record['avg_speed']} km/h
最快速度: {record['max_speed']} km/h

{'=' * 60}
球速與軌跡數據
{'=' * 60}
"""
        
        if ball_record:
            text += f"""球速: {ball_record['ball_speed']} km/h
ballID: {ball_record['ballID']}

正在載入球的飛行軌跡圖...
"""
        else:
            text += """球速: 尚無資料
球的飛行軌跡圖: 尚無資料

提示: 此次揮擊尚未上傳球速數據
您可以在「球速數據上傳」頁面補充這些資訊
"""
        
        text += f"\n{'=' * 60}\n"
        
        return text
    
    def load_and_display_image(self, url: str):
        """
        載入並顯示圖片
        Args:
            url: 圖片URL
        """
        self.loading_label.config(text="正在載入圖片...")
        
        def load_image():
            try:
                # 載入圖片
                image_config = GUI_CONFIG['image']
                photo = load_image_from_url(
                    url,
                    max_width=image_config['max_width'],
                    max_height=image_config['max_height'],
                    timeout=image_config['timeout']
                )
                
                # 在主線程更新UI
                self.after(0, self._update_image_display, photo, url, None)
                
            except Exception as e:
                # 錯誤處理
                self.after(0, self._update_image_display, None, url, str(e))
        
        # 在新線程中載入圖片以避免凍結UI
        thread = threading.Thread(target=load_image, daemon=True)
        thread.start()
    
    def _update_image_display(self, photo, url: str, error: str = None):
        """
        更新圖片顯示(在主線程中調用)
        Args:
            photo: ImageTk.PhotoImage 或 None
            url: 圖片URL
            error: 錯誤訊息
        """
        self.loading_label.config(text="")
        
        if error:
            self.image_label.config(
                text=f"圖片載入失敗: {error}\n\n圖片網址:\n{url}"
            )
        elif photo:
            self.current_image = photo  # 保持引用
            self.image_label.config(image=photo, text='')
        else:
            self.image_label.config(
                text=f"圖片載入失敗\n\n圖片網址:\n{url}"
            )
    
    def on_show(self):
        """頁面顯示時的回調"""
        # 滾動到頂部
        self.info_text.see("1.0")
