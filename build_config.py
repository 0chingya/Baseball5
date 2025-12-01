# build_config.py
"""
PyInstaller 打包配置
"""

# 應用資訊
APP_NAME = "棒球訓練分析系統"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Your Name"

# 打包選項
ONE_FILE = True          # True=單一exe, False=多檔案
CONSOLE = False          # True=顯示控制台, False=隱藏控制台
ICON = "icon.ico"        # 圖示文件 (如果沒有就用 None)

# 需要包含的數據文件
DATA_FILES = [
    ('serviceAccountKey.json', '.'),  # Firebase 金鑰
]

# 需要包含的隱藏模組
HIDDEN_IMPORTS = [
    'firebase_admin',
    'google.cloud.firestore',
    'pymongo',
    'scipy',
    'numpy',
    'PIL',
    'google.generativeai',
]