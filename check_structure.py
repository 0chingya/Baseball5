# check_structure.py
"""
檢查專案結構和診斷導入問題
"""

import os
import sys

def check_structure():
    print("=" * 70)
    print("專案結構檢查工具")
    print("=" * 70)
    print()
    
    # 當前目錄
    current_dir = os.getcwd()
    print(f"📁 當前目錄: {current_dir}")
    print()
    
    # 檢查必要的資料夾
    required_folders = ['database', 'utils', 'pages']
    required_files = ['main.py', 'config.py']
    
    print("🔍 檢查必要的資料夾和文件:")
    print()
    
    all_good = True
    
    # 檢查文件
    for file in required_files:
        exists = os.path.exists(file)
        status = "✅" if exists else "❌"
        print(f"{status} {file}")
        if not exists:
            all_good = False
    
    print()
    
    # 檢查資料夾
    for folder in required_folders:
        exists = os.path.exists(folder)
        is_dir = os.path.isdir(folder) if exists else False
        has_init = os.path.exists(os.path.join(folder, '__init__.py')) if is_dir else False
        
        if exists and is_dir and has_init:
            print(f"✅ {folder}/ (完整)")
            
            # 列出資料夾中的 .py 文件
            py_files = [f for f in os.listdir(folder) if f.endswith('.py')]
            for py_file in py_files:
                print(f"   └─ {py_file}")
        else:
            print(f"❌ {folder}/", end="")
            if not exists:
                print(" (不存在)")
                all_good = False
            elif not is_dir:
                print(" (不是資料夾)")
                all_good = False
            elif not has_init:
                print(" (缺少 __init__.py)")
                all_good = False
        print()
    
    # 檢查 Python 路徑
    print("🐍 Python 搜尋路徑:")
    for i, path in enumerate(sys.path[:5], 1):
        print(f"   {i}. {path}")
    print()
    
    # 總結
    print("=" * 70)
    if all_good:
        print("✅ 專案結構正確!")
        print()
        print("如果仍然有導入問題,請嘗試:")
        print("1. 重新啟動終端")
        print("2. 確認在正確的目錄下執行")
        print("3. 運行: python -c \"import database; print(database.__file__)\"")
    else:
        print("❌ 發現問題!")
        print()
        print("請按照以下步驟修復:")
        print()
        
        # 生成修復命令
        for folder in required_folders:
            if not os.path.exists(folder):
                print(f"1. 建立資料夾: mkdir {folder}")
            if os.path.exists(folder) and not os.path.exists(os.path.join(folder, '__init__.py')):
                # Windows
                print(f"2. 建立 __init__.py:")
                print(f"   type nul > {folder}\\__init__.py")
                # Linux/Mac 註解
                print(f"   # Linux/Mac: touch {folder}/__init__.py")
    
    print("=" * 70)

if __name__ == "__main__":
    check_structure()