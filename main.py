# main.py
"""
棒球訓練分析系統 - 主程式
重構後的模組化架構
"""

import tkinter as tk
from typing import Dict, Any, Optional
import sys

# 導入配置
from config import (
    DATABASE_TYPE, 
    MONGODB_CONFIG, 
    GUI_CONFIG, 
    validate_config
)

# 導入資料庫處理器
from database import MongoDBHandler, FirebaseHandler

# 導入頁面
from pages import (
    LoginPage,
    RegisterPage,
    HomePage,
    OfflineTrainingPage,
    RealtimePage,
    UploadAnalysisPage,
    OfflineDataUploadPage,
    BallSpeedUploadPage,
    OverallReportPage,
    HistoryPage,
    DetailPage
)


class BaseballTrainingApp(tk.Tk):
    """棒球訓練分析系統主應用"""
    
    def __init__(self):
        super().__init__()
        
        # 設置視窗屬性
        self.title(GUI_CONFIG['window_title'])
        self.geometry(GUI_CONFIG['window_size'])
        self.resizable(True, True)
        
        # 當前登入使用者
        self.current_user: Optional[Dict[str, Any]] = None
        
        # 初始化資料庫
        self.db = None
        if not self.init_database():
            self.show_error_and_exit("資料庫連接失敗,請檢查網路連線和配置")
            return
        
        # 建立UI容器
        self.container = tk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # 儲存所有頁面
        self.frames: Dict[str, tk.Frame] = {}
        
        # 初始化所有頁面
        self.init_pages()
        
        # 顯示登入頁面
        self.show_frame("LoginPage")
        
        # 綁定關閉事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def init_database(self) -> bool:
        """
        初始化資料庫連接
        Returns:
            bool: 是否成功連接
        """
        try:
            print(f"正在連接 {DATABASE_TYPE} 資料庫...")
            
            if DATABASE_TYPE == 'mongodb':
                self.db = MongoDBHandler(
                    mongo_uri=MONGODB_CONFIG['uri'],
                    database_name=MONGODB_CONFIG['database_name']
                )
            elif DATABASE_TYPE == 'firebase':
                from config import FIREBASE_CONFIG
                self.db = FirebaseHandler(FIREBASE_CONFIG)
            else:
                print(f"不支援的資料庫類型: {DATABASE_TYPE}")
                return False
            
            # 嘗試連接
            if self.db.connect():
                print("✓ 資料庫連接成功")
                return True
            else:
                print("✗ 資料庫連接失敗")
                return False
                
        except Exception as e:
            print(f"✗ 資料庫初始化錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def init_pages(self):
        """初始化所有頁面"""
        # 定義所有頁面類
        page_classes = {
            "LoginPage": LoginPage,
            "RegisterPage": RegisterPage,
            "HomePage": HomePage,
            "OfflineTrainingPage": OfflineTrainingPage,
            "RealtimePage": RealtimePage,
            "UploadAnalysisPage": UploadAnalysisPage,
            "OfflineDataUploadPage": OfflineDataUploadPage,
            "BallSpeedUploadPage": BallSpeedUploadPage,
            "OverallReportPage": OverallReportPage,
            "HistoryPage": HistoryPage,
            "DetailPage": DetailPage,
        }
        
        # 建立所有頁面實例
        for page_name, PageClass in page_classes.items():
            try:
                frame = PageClass(parent=self.container, controller=self)
                self.frames[page_name] = frame
                frame.grid(row=0, column=0, sticky="nsew")
                print(f"✓ 頁面建立成功: {page_name}")
            except Exception as e:
                print(f"✗ 頁面建立失敗 {page_name}: {e}")
                import traceback
                traceback.print_exc()
    
    def show_frame(self, page_name: str):
        """
        顯示指定頁面
        Args:
            page_name: 頁面名稱
        """
        if page_name not in self.frames:
            print(f"⚠️  頁面不存在: {page_name}")
            return
        
        frame = self.frames[page_name]
        frame.tkraise()
        
        # 如果頁面有 on_show 方法,則調用它
        if hasattr(frame, 'on_show'):
            try:
                frame.on_show()
            except Exception as e:
                print(f"⚠️  頁面 {page_name} 的 on_show 方法執行失敗: {e}")
    
    def on_closing(self):
        """視窗關閉時的處理"""
        # 關閉資料庫連接
        if self.db:
            self.db.disconnect()
        
        # 銷毀視窗
        self.destroy()
    
    def show_error_and_exit(self, message: str):
        """顯示錯誤訊息並退出"""
        from tkinter import messagebox
        messagebox.showerror("錯誤", message)
        sys.exit(1)


def main():
    """主函數"""
    # 驗證配置
    print("=" * 70)
    print("棒球訓練分析系統 v2.0")
    print("=" * 70)
    
    if not validate_config():
        print("\n⚠️  警告: 部分配置未完成,某些功能可能無法使用")
        print("請檢查 config.py 文件\n")
    
    try:
        # 建立並運行應用
        app = BaseballTrainingApp()
        app.mainloop()
        
    except Exception as e:
        print(f"\n✗ 程式執行錯誤: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()