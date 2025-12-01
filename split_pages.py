# split_pages.py
"""
自動分離錯誤合併的頁面文件
"""

import os

# 正確的 base_page.py
BASE_PAGE = '''# pages/base_page.py
"""
頁面基類
所有頁面繼承此類,統一管理共同的功能
"""

import tkinter as tk
from typing import Optional, Dict, Any


class BasePage(tk.Frame):
    """頁面基類"""
    
    def __init__(self, parent, controller):
        """
        初始化頁面
        Args:
            parent: 父容器
            controller: 主應用控制器
        """
        super().__init__(parent)
        self.controller = controller
        self.db = controller.db  # 資料庫處理器
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """取得當前登入的使用者"""
        return self.controller.current_user
    
    def get_user_id(self) -> Optional[str]:
        """取得當前使用者ID"""
        user = self.get_current_user()
        return user['userID'] if user else None
    
    def show_error(self, title: str, message: str):
        """顯示錯誤訊息"""
        from tkinter import messagebox
        messagebox.showerror(title, message)
    
    def show_info(self, title: str, message: str):
        """顯示資訊訊息"""
        from tkinter import messagebox
        messagebox.showinfo(title, message)
    
    def show_warning(self, title: str, message: str):
        """顯示警告訊息"""
        from tkinter import messagebox
        messagebox.showwarning(title, message)
    
    def navigate_to(self, page_name: str):
        """導航到其他頁面"""
        self.controller.show_frame(page_name)
    
    def on_show(self):
        """
        頁面顯示時的回調
        子類可以覆寫此方法來實現頁面刷新邏輯
        """
        pass
'''

def main():
    print("=" * 70)
    print("修復頁面文件結構")
    print("=" * 70)
    print()
    
    # 修復 base_page.py
    base_page_path = os.path.join('pages', 'base_page.py')
    
    if os.path.exists(base_page_path):
        # 備份
        import shutil
        shutil.copy2(base_page_path, base_page_path + '.backup')
        print(f"✅ 已備份: {base_page_path}.backup")
        
        # 寫入正確內容
        with open(base_page_path, 'w', encoding='utf-8') as f:
            f.write(BASE_PAGE)
        print(f"✅ 已修復: {base_page_path}")
    else:
        print(f"❌ 找不到: {base_page_path}")
    
    print()
    print("=" * 70)
    print("完成!")
    print("=" * 70)
    print()
    print("請手動檢查:")
    print("1. pages/login_page.py - 應該包含 LoginPage 類")
    print("2. pages/home_page.py - 應該包含 HomePage 類")
    print("3. 如果這些文件是空的或缺失,請使用我提供的代碼")
    print()
    print("然後執行: python main.py")
    print()

if __name__ == "__main__":
    main()