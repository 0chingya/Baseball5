# pages/offline_data_upload_page.py
"""
離線數據上傳頁面
處理訓練數據的上傳和分析
"""

import tkinter as tk
from tkinter import filedialog, scrolledtext
import os
from datetime import datetime
from .base_page import BasePage
from config import GUI_CONFIG, SYSTEM_CONFIG
from utils import IDGenerator
from utils.imu_analysis import IMUAnalyzer
from utils.data_processing import DataProcessor


class OfflineDataUploadPage(BasePage):
    """離線數據上傳頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.analyzer = IMUAnalyzer()
        self.processor = DataProcessor()
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="離線資料上傳",
            font=("Arial", 20, "bold")
        ).pack(pady=15)
        
        # 輸入區域
        input_frame = tk.Frame(self)
        input_frame.pack(pady=10)
        
        # 日期
        tk.Label(
            input_frame,
            text="日期:",
            font=("Arial", 11)
        ).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        
        self.date_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=15
        )
        self.date_entry.insert(0, datetime.now().strftime("%Y%m%d"))
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # 第幾次訓練
        tk.Label(
            input_frame,
            text="第幾次訓練:",
            font=("Arial", 11)
        ).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        
        self.session_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=15
        )
        self.session_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # 第幾個動作
        tk.Label(
            input_frame,
            text="第幾個動作:",
            font=("Arial", 11)
        ).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        
        self.action_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            width=15
        )
        self.action_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # 檔案選擇
        file_frame = tk.Frame(self)
        file_frame.pack(pady=10)
        
        self.file_var = tk.StringVar()
        tk.Entry(
            file_frame,
            textvariable=self.file_var,
            width=50,
            font=("Arial", 10),
            state='readonly'
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            file_frame,
            text="選擇檔案",
            command=self.pick_file,
            font=("Arial", 10)
        ).pack(side=tk.LEFT)
        
        # 分析按鈕
        tk.Button(
            self,
            text="開始分析並上傳",
            command=self.analyze_and_upload,
            font=("Arial", 12),
            width=20,
            height=2,
            bg=colors['primary'],
            fg="white"
        ).pack(pady=10)
        
        # 結果顯示
        self.result_text = scrolledtext.ScrolledText(
            self,
            height=15,
            font=("Consolas", 9)
        )
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 返回按鈕
        tk.Button(
            self,
            text="返回",
            command=lambda: self.navigate_to("UploadAnalysisPage"),
            font=("Arial", 11),
            width=12
        ).pack(pady=10)
    
    def pick_file(self):
        """選擇檔案"""
        file_path = filedialog.askopenfilename(
            title="選擇 IMU txt 檔案",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            self.file_var.set(file_path)
    
    def validate_input(self) -> tuple[bool, str]:
        """
        驗證輸入
        Returns:
            (is_valid, error_message)
        """
        file_path = self.file_var.get().strip()
        date_str = self.date_entry.get().strip()
        session = self.session_entry.get().strip()
        action = self.action_entry.get().strip()
        
        if not all([file_path, date_str, session, action]):
            return False, "請填寫所有欄位並選擇檔案"
        
        if not os.path.isfile(file_path):
            return False, "檔案不存在"
        
        # 驗證日期格式
        if len(date_str) != 8 or not date_str.isdigit():
            return False, "日期格式錯誤,應為 YYYYMMDD"
        
        # 驗證次數
        try:
            session_num = int(session)
            action_num = int(action)
            if session_num <= 0 or action_num <= 0:
                return False, "次數必須大於 0"
        except ValueError:
            return False, "次數必須是數字"
        
        return True, ""
    
    def analyze_and_upload(self):
        """分析並上傳數據"""
        # 驗證輸入
        is_valid, error_msg = self.validate_input()
        if not is_valid:
            self.show_error("錯誤", error_msg)
            return
        
        # 檢查登入
        if not self.get_current_user():
            self.show_error("錯誤", "請先登入")
            return
        
        file_path = self.file_var.get().strip()
        date_str = self.date_entry.get().strip()
        session_num = int(self.session_entry.get().strip())
        action_num = int(self.action_entry.get().strip())
        
        try:
            # 初始化結果顯示
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, "正在分析數據...\n\n")
            self.update()
            
            # 步驟1: 切割數據
            self.result_text.insert(tk.END, "步驟 1/2: 切割訓練數據\n")
            self.result_text.insert(tk.END, "=" * 70 + "\n")
            self.update()
            
            segments, segment_names = self.processor.split_swing_data(file_path)
            
            # 保存切割後的文件
            base_dir = os.path.dirname(file_path)
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            
            self.result_text.insert(tk.END, f"正在生成切割文件到: {base_dir}\n\n")
            self.update()
            
            temp_files = []
            for i, (seg, name) in enumerate(zip(segments, segment_names)):
                temp_path = os.path.join(
                    base_dir,
                    f"{base_name}_{name}{SYSTEM_CONFIG['temp_file_prefix']}.txt"
                )
                
                # 保存文件
                import numpy as np
                np.savetxt(temp_path, seg, fmt="%d")
                
                temp_files.append((temp_path, name))
                self.result_text.insert(
                    tk.END,
                    f"  ✓ 已生成: {name} ({len(seg)} 樣本)\n"
                )
                self.update()
            
            # 步驟2: 分析並上傳
            self.result_text.insert(tk.END, f"\n{'=' * 70}\n")
            self.result_text.insert(tk.END, "步驟 2/2: 分析各段數據並上傳\n")
            self.result_text.insert(tk.END, "=" * 70 + "\n\n")
            self.update()
            
            results = []
            user_id = self.get_user_id()
            
            for swing_num, (temp_path, name) in enumerate(temp_files):
                try:
                    self.result_text.insert(tk.END, f"正在分析【{name}】...\n")
                    self.update()
                    
                    # 分析數據
                    metrics = self.analyzer.compute_metrics(temp_path)
                    
                    # 生成 recordID
                    record_id = IDGenerator.generate_record_id(
                        date_str, session_num, action_num, swing_num
                    )
                    
                    # 準備記錄數據
                    record_data = {
                        "userID": user_id,
                        "date": date_str,
                        "time": datetime.now().strftime(SYSTEM_CONFIG['time_format']),
                        "avg_acceleration": metrics['avg_acceleration'],
                        "max_acceleration": metrics['max_acceleration'],
                        "avg_speed": metrics['avg_speed'],
                        "max_speed": metrics['max_speed'],
                        "recordID": record_id
                    }
                    
                    # 上傳到資料庫
                    success = self.db.create_record(record_data)
                    
                    if success:
                        results.append({
                            'name': name,
                            'metrics': metrics,
                            'record_id': record_id,
                            'temp_file': temp_path,
                            'success': True
                        })
                        self.result_text.insert(tk.END, "  ✓ 完成\n\n")
                    else:
                        results.append({
                            'name': name,
                            'error': '資料庫上傳失敗',
                            'temp_file': temp_path,
                            'success': False
                        })
                        self.result_text.insert(tk.END, "  ✗ 上傳失敗\n\n")
                    
                    self.update()
                    
                except Exception as e:
                    results.append({
                        'name': name,
                        'error': str(e),
                        'temp_file': temp_path,
                        'success': False
                    })
                    self.result_text.insert(tk.END, f"  ✗ 錯誤: {str(e)}\n\n")
                    self.update()
            
            # 顯示完整結果
            self.display_results(results, date_str, session_num, action_num, base_dir)
            
            # 統計成功數量
            success_count = sum(1 for r in results if r.get('success', False))
            
            if success_count == len(results):
                self.show_info(
                    "成功",
                    f"分析完成並已上傳 {success_count} 筆資料!\n\n"
                    f"切割文件已保存,可用於進一步檢查。"
                )
            else:
                self.show_warning(
                    "部分成功",
                    f"成功上傳 {success_count}/{len(results)} 筆資料\n"
                    f"請檢查結果顯示區的錯誤訊息"
                )
            
        except Exception as e:
            error_msg = f"分析失敗: {str(e)}\n\n{'-' * 50}\n"
            import traceback
            error_msg += traceback.format_exc()
            
            self.result_text.insert(tk.END, f"\n{error_msg}")
            self.show_error("錯誤", f"分析失敗: {str(e)}")
    
    def display_results(self, results, date_str, session, action, base_dir):
        """顯示完整結果"""
        result_text = f"""
{'=' * 70}
分析完成 - 共分析 {len(results)} 筆資料
{'=' * 70}
日期: {date_str}
第 {session} 次訓練的第 {action} 個動作

切割文件已保存在: {base_dir}

"""
        
        for res in results:
            if not res.get('success', False):
                result_text += f"""
【{res['name']}】- 分析失敗
錯誤訊息: {res.get('error', '未知錯誤')}
切割文件: {res['temp_file']}
{'=' * 70}
"""
            else:
                metrics = res['metrics']
                result_text += f"""
【{res['name']}】
recordID: {res['record_id']}
切割文件: {res['temp_file']}

加速度指標:
  平均加速度: {metrics['avg_acceleration']} m/s²
  最大加速度: {metrics['max_acceleration']} m/s²

速度指標:
  平均速度: {metrics['avg_speed']} km/h
  最快速度: {metrics['max_speed']} km/h

{'=' * 70}
"""
        
        result_text += f"""
✓ 所有資料已成功上傳至資料庫!

重要提示:
- 切割後的文件已保存在原文件所在資料夾
- 如果分析結果差異很大,請使用 segment_inspector.py 檢查切割文件
- 切割文件可用於進一步的數據驗證和分析
"""
        
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, result_text)
    
    def on_show(self):
        """頁面顯示時重置"""
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y%m%d"))
        self.session_entry.delete(0, tk.END)
        self.action_entry.delete(0, tk.END)
        self.file_var.set("")
        self.result_text.delete("1.0", tk.END)
