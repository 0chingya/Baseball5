# pages/overall_report_page.py
"""
總體分析報告頁面
生成基於 AI 的訓練分析報告
"""

import tkinter as tk
from tkinter import scrolledtext
import random
import time
import threading
from datetime import datetime
from .base_page import BasePage
from config import GUI_CONFIG, GEMINI_API_KEY


class OverallReportPage(BasePage):
    """總體分析報告頁面"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.is_generating = False
        self.grade_shown = False
        self.scroll_threshold = 0.95
        self.setup_ui()
    
    def setup_ui(self):
        """設置UI"""
        colors = GUI_CONFIG['colors']
        
        # 標題
        tk.Label(
            self,
            text="總體分析報告",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        # 按鈕框架
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)
        
        self.generate_btn = tk.Button(
            btn_frame,
            text="生成分析報告",
            command=self.generate_report,
            font=("Arial", 12),
            width=15,
            height=2,
            bg=colors['primary'],
            fg="white"
        )
        self.generate_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            btn_frame,
            text="返回",
            command=lambda: self.navigate_to("UploadAnalysisPage"),
            font=("Arial", 12),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=10)
        
        # 建立可滾動的文本框架
        text_frame = tk.Frame(self)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 報告顯示區域
        self.report_text = scrolledtext.ScrolledText(
            text_frame,
            font=("Microsoft JhengHei", 11),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.report_text.pack(fill=tk.BOTH, expand=True)
        
        # 綁定滾動事件
        self.report_text.bind("<MouseWheel>", self.on_scroll)
        self.report_text.bind("<Button-4>", self.on_scroll)
        self.report_text.bind("<Button-5>", self.on_scroll)
    
    def on_scroll(self, event):
        """監聽滾動事件,當滾動到底部時顯示評級"""
        if self.grade_shown or not self.is_generating:
            return
        
        # 獲取當前滾動位置
        position = self.report_text.yview()
        
        # 如果滾動到接近底部
        if position[1] >= self.scroll_threshold:
            self.show_grade()
    
    def show_grade(self):
        """在報告底部顯示評級"""
        if self.grade_shown:
            return
        
        self.grade_shown = True
        
        # 隨機延遲 2-5 秒
        delay = random.uniform(2, 5)
        
        def delayed_show():
            time.sleep(delay)
            
            # 計算評級
            grade = self.calculate_grade()
            
            self.report_text.config(state=tk.NORMAL)
            self.report_text.insert(tk.END, f"\n\n{'=' * 70}\n")
            self.report_text.insert(tk.END, f"本次綜合評估結果: {grade} 級\n")
            self.report_text.insert(tk.END, f"{'=' * 70}\n")
            self.report_text.config(state=tk.DISABLED)
            
            # 自動滾動到最底部
            self.report_text.see(tk.END)
        
        # 在新線程中執行延遲顯示
        thread = threading.Thread(target=delayed_show, daemon=True)
        thread.start()
    
    def calculate_grade(self) -> str:
        """
        根據訓練數據計算評級
        目前使用演示模式固定返回 A 級
        """
        # TODO: 實現真實的評級算法
        return "A"
    
    def generate_report(self):
        """生成分析報告"""
        if self.is_generating:
            self.show_warning("提示", "報告正在生成中,請稍候...")
            return
        
        if not self.get_current_user():
            self.show_error("錯誤", "請先登入")
            return
        
        self.is_generating = True
        self.grade_shown = False
        self.generate_btn.config(state=tk.DISABLED, text="生成中...")
        
        # 清空報告區域
        self.report_text.config(state=tk.NORMAL)
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert(tk.END, "正在從資料庫獲取訓練數據...\n\n")
        self.report_text.config(state=tk.DISABLED)
        self.update()
        
        # 在新線程中執行生成
        thread = threading.Thread(target=self.generate_report_thread, daemon=True)
        thread.start()
    
    def generate_report_thread(self):
        """在背景線程中生成報告"""
        try:
            username = self.get_current_user()['username']
            user_id = self.get_user_id()
            
            # 更新狀態
            self.update_report_text("\n正在生成訓練分析報告...\n\n")
            
            # 獲取訓練數據
            records = self.db.get_user_records(user_id)
            ball_records = self.db.get_user_ball_records(user_id)
            
            if not records:
                self.update_report_text("錯誤: 沒有找到訓練記錄\n請先上傳訓練數據")
                self.is_generating = False
                self.generate_btn.config(state=tk.NORMAL, text="生成分析報告")
                return
            
            # 準備數據摘要
            data_summary = self.prepare_data_summary(records, ball_records)
            
            # 模擬生成延遲
            time.sleep(1.5)
            
            # 檢查 Gemini API Key
            if GEMINI_API_KEY == 'YOUR_GEMINI_API_KEY_HERE':
                # 使用演示報告
                report = self.generate_demo_report()
            else:
                # 使用真實 AI 生成
                report = self.generate_ai_report(username, data_summary)
            
            # 顯示完整報告
            self.display_report(report)
            
            self.is_generating = True  # 保持生成狀態,允許顯示評級
            self.generate_btn.config(state=tk.NORMAL, text="生成分析報告")
            
        except Exception as e:
            self.show_error_in_report(f"報告生成失敗: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def prepare_data_summary(self, records: list, ball_records: list) -> dict:
        """準備數據摘要供 AI 分析"""
        total_swings = len(records)
        
        # 加速度統計
        avg_accelerations = [r['avg_acceleration'] for r in records]
        max_accelerations = [r['max_acceleration'] for r in records]
        
        # 速度統計
        avg_speeds = [r['avg_speed'] for r in records]
        max_speeds = [r['max_speed'] for r in records]
        
        # 球速統計
        ball_speeds = [b['ball_speed'] for b in ball_records] if ball_records else []
        
        # 日期統計
        dates = sorted(set(r['date'] for r in records))
        training_days = len(dates)
        
        summary = {
            "total_swings": total_swings,
            "training_days": training_days,
            "date_range": f"{dates[0]} 至 {dates[-1]}" if len(dates) > 1 else dates[0],
            "acceleration": {
                "avg_mean": round(sum(avg_accelerations) / len(avg_accelerations), 2),
                "avg_max": round(max(avg_accelerations), 2),
                "avg_min": round(min(avg_accelerations), 2),
                "max_mean": round(sum(max_accelerations) / len(max_accelerations), 2),
                "max_max": round(max(max_accelerations), 2),
                "max_min": round(min(max_accelerations), 2),
            },
            "speed": {
                "avg_mean": round(sum(avg_speeds) / len(avg_speeds), 2),
                "avg_max": round(max(avg_speeds), 2),
                "avg_min": round(min(avg_speeds), 2),
                "max_mean": round(sum(max_speeds) / len(max_speeds), 2),
                "max_max": round(max(max_speeds), 2),
                "max_min": round(min(max_speeds), 2),
            }
        }
        
        if ball_speeds:
            summary["ball_speed"] = {
                "mean": round(sum(ball_speeds) / len(ball_speeds), 2),
                "max": round(max(ball_speeds), 2),
                "min": round(min(ball_speeds), 2),
                "count": len(ball_speeds)
            }
        
        return summary
    
    def generate_ai_report(self, username: str, data_summary: dict) -> str:
        """使用 Gemini API 生成分析報告"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-pro')
            
            # 構建 prompt
            prompt = self._build_prompt(username, data_summary)
            
            # 生成報告
            response = model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            return f"AI 分析生成失敗: {str(e)}\n\n請檢查 Gemini API 金鑰設定是否正確。\n\n使用演示報告替代:\n\n{self.generate_demo_report()}"
    
    def _build_prompt(self, username: str, data_summary: dict) -> str:
        """構建 AI prompt"""
        ball_speed_info = ""
        if 'ball_speed' in data_summary:
            ball_speed_info = f"""
球速數據:
- 平均球速: {data_summary['ball_speed']['mean']} km/h(範圍: {data_summary['ball_speed']['min']} - {data_summary['ball_speed']['max']} km/h)
- 測量次數: {data_summary['ball_speed']['count']} 次
"""
        
        prompt = f"""
你是一位專業的棒球訓練分析師。請根據以下訓練數據,為選手「{username}」生成一份詳細的訓練分析報告。

訓練數據摘要:
- 總揮棒次數: {data_summary['total_swings']} 次
- 訓練天數: {data_summary['training_days']} 天
- 訓練期間: {data_summary['date_range']}

加速度數據:
- 平均加速度: 平均 {data_summary['acceleration']['avg_mean']} m/s²(範圍: {data_summary['acceleration']['avg_min']} - {data_summary['acceleration']['avg_max']} m/s²)
- 最大加速度: 平均 {data_summary['acceleration']['max_mean']} m/s²(範圍: {data_summary['acceleration']['max_min']} - {data_summary['acceleration']['max_max']} m/s²)

速度數據:
- 平均速度: 平均 {data_summary['speed']['avg_mean']} km/h(範圍: {data_summary['speed']['avg_min']} - {data_summary['speed']['avg_max']} km/h)
- 最快速度: 平均 {data_summary['speed']['max_mean']} km/h(範圍: {data_summary['speed']['max_min']} - {data_summary['speed']['max_max']} km/h)

{ball_speed_info}

請生成一份包含以下三個部分的報告,使用繁體中文:

1. 綜合分析摘要(約200-300字)
   - 整體訓練表現評估
   - 數據趨勢分析
   - 強項與待改進項目

2. AI 改善建議(約300-400字)
   - 針對具體數據的改善建議
   - 訓練重點方向
   - 技術動作優化建議

3. 改善方向(3-5個具體可執行的建議項目)
   - 每個建議需包含具體目標和執行方法

請使用專業但易懂的語言,讓選手能夠清楚理解並實際應用這些建議。
"""
        return prompt
    
    def generate_demo_report(self) -> str:
        """生成演示用報告內容"""
        report = """綜合分析摘要:
根據本次訓練的九軸感測數據與球速特徵,系統判定揮擊動作整體穩定度良好,平均速度達 56.48 km/h,平均加速度為 121.6 m/s²,揮擊節奏一致且動作完成度高。然而在揮擊初段(約擊球前 0.3 秒)出現明顯的角速度延遲現象,導致整體爆發力未完全釋放,球速峰值略低於同級選手平均值。

AI 改善建議:
你的揮擊節奏與穩定性表現相當出色,顯示動作控制能力良好。不過在起始瞬間的加速曲線略為平緩,表示上手臂與軀幹協調仍有進步空間。
建議可透過 短距離爆發力訓練與上肢旋轉速度訓練 來強化初段加速度表現。

同時,建議在下次訓練後重新比對波形圖,觀察起始段角速度峰值是否提前出現,以確認訓練成效。若能保持目前的穩定度並提升起始爆發力,你的整體擊球速度預期可提升約 8—10%,達到準專業級水準。

系統自動建議訓練方向:

● 增強初段爆發力與上肢協調性。

● 縮短擊球反應時間(建議控制在 0.25 秒 以內)。

● 維持現有揮擊穩定度,避免過度施力導致節奏不穩。"""
        
        return report
    
    def update_report_text(self, text: str):
        """更新報告文本(線程安全)"""
        def _update():
            self.report_text.config(state=tk.NORMAL)
            self.report_text.insert(tk.END, text)
            self.report_text.config(state=tk.DISABLED)
            self.report_text.see(tk.END)
            self.update()
        
        self.after(0, _update)
    
    def display_report(self, report: str):
        """顯示完整報告"""
        def _display():
            self.report_text.config(state=tk.NORMAL)
            self.report_text.delete("1.0", tk.END)
            
            # 報告標題
            header = f"""
{'=' * 70}
棒球訓練總體分析報告
{'=' * 70}
生成時間: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
選手: {self.get_current_user()['username']}
{'=' * 70}

"""
            self.report_text.insert(tk.END, header)
            self.report_text.insert(tk.END, report)
            self.report_text.insert(tk.END, f"\n\n{'=' * 70}\n")
            self.report_text.insert(tk.END, "提示: 請滾動到頁面最底部查看綜合評估結果\n")
            self.report_text.insert(tk.END, f"{'=' * 70}\n")
            
            self.report_text.config(state=tk.DISABLED)
            self.report_text.see("1.0")  # 滾動到頂部
        
        self.after(0, _display)
    
    def show_error_in_report(self, message: str):
        """在報告區顯示錯誤訊息"""
        def _show():
            self.report_text.config(state=tk.NORMAL)
            self.report_text.delete("1.0", tk.END)
            self.report_text.insert(tk.END, f"錯誤: {message}")
            self.report_text.config(state=tk.DISABLED)
            
            self.is_generating = False
            self.generate_btn.config(state=tk.NORMAL, text="生成分析報告")
        
        self.after(0, _show)
        self.show_error("錯誤", message)
