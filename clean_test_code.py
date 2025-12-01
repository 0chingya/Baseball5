# clean_test_code.py
"""
自動清理所有頁面文件中的測試代碼
避免循環導入問題
"""

import os
import re

def clean_test_code(file_path):
    """清理文件中的測試代碼"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 檢查是否有測試代碼
        if 'if __name__ == "__main__":' not in content:
            return False, "沒有測試代碼"
        
        # 找到 if __name__ 的位置
        lines = content.split('\n')
        clean_lines = []
        skip = False
        
        for line in lines:
            if 'if __name__ == "__main__":' in line:
                skip = True
                continue
            
            if not skip:
                clean_lines.append(line)
        
        # 移除尾部多餘的空行
        while clean_lines and not clean_lines[-1].strip():
            clean_lines.pop()
        
        # 寫回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(clean_lines))
            f.write('\n')  # 結尾加一個空行
        
        return True, "已清理"
    
    except Exception as e:
        return False, f"錯誤: {e}"

def main():
    print("=" * 70)
    print("清理測試代碼工具")
    print("=" * 70)
    print()
    
    # 需要清理的文件
    pages_folder = 'pages'
    
    if not os.path.exists(pages_folder):
        print("❌ 找不到 pages 資料夾")
        return
    
    # 獲取所有 .py 文件
    py_files = [f for f in os.listdir(pages_folder) if f.endswith('.py') and f != '__init__.py']
    
    print(f"找到 {len(py_files)} 個頁面文件")
    print()
    
    cleaned_count = 0
    
    for py_file in py_files:
        file_path = os.path.join(pages_folder, py_file)
        success, message = clean_test_code(file_path)
        
        if success:
            print(f"✅ {py_file}: {message}")
            cleaned_count += 1
        else:
            print(f"ℹ️  {py_file}: {message}")
    
    print()
    print("=" * 70)
    print(f"完成! 已清理 {cleaned_count} 個文件")
    print("=" * 70)
    print()
    
    if cleaned_count > 0:
        print("🎉 測試代碼已清理!")
        print()
        print("現在執行:")
        print("  python main.py")
    else:
        print("ℹ️  沒有發現需要清理的測試代碼")
    
    print()

if __name__ == "__main__":
    main()