# config.py
"""
系統配置文件
集中管理所有配置項目,方便維護和切換環境
"""

import os
from typing import Literal

# ==================== 資料庫配置 ====================

# 選擇使用的資料庫類型: 'mongodb' 或 'firebase'
DATABASE_TYPE: Literal['mongodb', 'firebase'] = 'mongodb'  # 改成 'firebase' 即可切換

# MongoDB 配置
MONGODB_CONFIG = {
    'uri': "mongodb+srv://chingya:xTM9lvggrXsp1UxW@cluster0.ubzgaba.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0",
    'database_name': '5baseball',
    'collections': {
        'users': '5baseball_user',
        'records': '5baseball_record',
        'balls': '5baseball_ball'
    }
}

# Firebase 配置
# 方法1: 使用服務帳戶 JSON 文件 (推薦)
FIREBASE_CONFIG = {
    'service_account_path': os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH', 'path/to/serviceAccountKey.json'),
}

# 方法2: 使用環境變數中的配置 (適合部署)
# FIREBASE_CONFIG = {
#     'project_id': os.getenv('FIREBASE_PROJECT_ID', ''),
#     'private_key_id': os.getenv('FIREBASE_PRIVATE_KEY_ID', ''),
#     'private_key': os.getenv('FIREBASE_PRIVATE_KEY', ''),
#     'client_email': os.getenv('FIREBASE_CLIENT_EMAIL', ''),
#     'client_id': os.getenv('FIREBASE_CLIENT_ID', ''),
#     'client_x509_cert_url': os.getenv('FIREBASE_CLIENT_CERT_URL', ''),
# }

# ==================== API 配置 ====================

# Gemini API 配置
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'YOUR_GEMINI_API_KEY_HERE')

# ==================== IMU 數據分析配置 ====================

IMU_CONFIG = {
    'sampling_rate': 80,  # Hz
    'accelerometer_range': 16,  # g
    'gyroscope_range': 2000,  # deg/s
    'gravity': 9.81,  # m/s²
    
    # 濾波器參數
    'filter': {
        'cutoff_frequency': 10,  # Hz
        'filter_order': 4,
        'filter_type': 'low'
    },
    
    # 數據切割參數
    'segmentation': {
        'peak_prominence': 5000,
        'peak_distance_seconds': 5,
        'peak_height': 20000,
        'acc_threshold': 10000,
        'gyro_threshold': 5000,
        'min_samples': 20,
        'max_duration_seconds': 1.0,
        'buffer_samples': 10
    }
}

# ==================== GUI 配置 ====================

GUI_CONFIG = {
    'window_title': '棒球訓練分析系統',
    'window_size': '900x700',
    'default_font': ('Arial', 12),
    'title_font': ('Arial', 24, 'bold'),
    
    # 顏色主題
    'colors': {
        'primary': '#4CAF50',
        'secondary': '#2196F3',
        'warning': '#FF9800',
        'accent': '#9C27B0',
        'text': '#000000',
        'background': '#FFFFFF'
    },
    
    # 圖片載入
    'image': {
        'max_width': 600,
        'max_height': 500,
        'timeout': 10  # 秒
    }
}

# ==================== 系統配置 ====================

SYSTEM_CONFIG = {
    'debug_mode': True,  # 開發模式
    'log_level': 'INFO',
    'temp_file_prefix': '_temp',
    'date_format': '%Y%m%d',
    'time_format': '%H:%M:%S',
    'datetime_format': '%Y-%m-%d %H:%M:%S'
}

# ==================== ID 生成規則 ====================

ID_CONFIG = {
    'user_prefix': 'user',
    'record_prefix': 'a',
    'ball_prefix': 'ball',
    
    # recordID 格式: a{date}{session:02d}{action:02d}{swing:02d}
    # ballID 格式: ball{date}{session:02d}{action:02d}{swing:02d}
}

# ==================== 揮棒名稱對應 ====================

SWING_NAMES = {
    0: "測試",
    1: "第一次揮擊",
    2: "第二次揮擊",
    3: "第三次揮擊",
    4: "第四次揮擊",
    5: "第五次揮擊"
}

# ==================== 工具函數 ====================

def get_database_config():
    """取得當前資料庫配置"""
    if DATABASE_TYPE == 'mongodb':
        return MONGODB_CONFIG
    elif DATABASE_TYPE == 'firebase':
        return FIREBASE_CONFIG
    else:
        raise ValueError(f"不支援的資料庫類型: {DATABASE_TYPE}")

def is_debug_mode():
    """是否為開發模式"""
    return SYSTEM_CONFIG['debug_mode']

def get_swing_name(swing_num: int) -> str:
    """取得揮棒次數對應的名稱"""
    return SWING_NAMES.get(swing_num, f"第{swing_num}次揮擊")

# ==================== 環境變數檢查 ====================

def validate_config():
    """驗證配置是否完整"""
    errors = []
    
    # 檢查資料庫配置
    if DATABASE_TYPE == 'mongodb':
        if not MONGODB_CONFIG['uri']:
            errors.append("MongoDB URI 未設定")
    elif DATABASE_TYPE == 'firebase':
        if not FIREBASE_CONFIG['api_key']:
            errors.append("Firebase API Key 未設定")
    
    # 檢查 API Key
    if GEMINI_API_KEY == 'YOUR_GEMINI_API_KEY_HERE':
        errors.append("Gemini API Key 未設定 (報告生成功能將無法使用)")
    
    if errors:
        print("⚠️  配置警告:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    print("✓ 配置驗證通過")
    return True

# 程式啟動時驗證配置
if __name__ == '__main__':
    validate_config()