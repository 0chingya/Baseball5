# utils/id_generator.py
"""
ID 生成器
統一管理所有ID的生成邏輯
"""

from datetime import datetime
from typing import Optional
from config import ID_CONFIG


class IDGenerator:
    """ID生成器類"""
    
    @staticmethod
    def generate_user_id(last_user_id: Optional[str] = None) -> str:
        """
        生成新的 userID
        Args:
            last_user_id: 最後一個使用者ID (例如: "user10")
        Returns:
            新的 userID (例如: "user11")
        """
        prefix = ID_CONFIG['user_prefix']
        
        if last_user_id:
            try:
                last_num = int(last_user_id.replace(prefix, ''))
                return f"{prefix}{last_num + 1}"
            except ValueError:
                return f"{prefix}1"
        else:
            return f"{prefix}1"
    
    @staticmethod
    def generate_record_id(date: str, session: int, action: int, swing: int) -> str:
        """
        生成 recordID
        Args:
            date: 日期字串 (格式: YYYYMMDD)
            session: 第幾次訓練
            action: 第幾個動作
            swing: 第幾次揮擊 (0=測試, 1-5=揮擊1-5)
        Returns:
            recordID (例如: "a20251110010203")
        """
        prefix = ID_CONFIG['record_prefix']
        # 移除日期中的分隔符
        date_part = date.replace('-', '').replace('/', '')
        return f"{prefix}{date_part}{session:02d}{action:02d}{swing:02d}"
    
    @staticmethod
    def generate_ball_id(date: str, session: int, action: int, swing: int) -> str:
        """
        生成 ballID
        Args:
            date: 日期字串 (格式: YYYYMMDD)
            session: 第幾次訓練
            action: 第幾個動作
            swing: 第幾次揮擊
        Returns:
            ballID (例如: "ball20251110010203")
        """
        prefix = ID_CONFIG['ball_prefix']
        date_part = date.replace('-', '').replace('/', '')
        return f"{prefix}{date_part}{session:02d}{action:02d}{swing:02d}"
    
    @staticmethod
    def parse_record_id(record_id: str) -> dict:
        """
        解析 recordID
        Args:
            record_id: recordID (例如: "a20251110010203")
        Returns:
            包含 date, session, action, swing 的字典
        """
        if not record_id.startswith(ID_CONFIG['record_prefix']):
            raise ValueError(f"無效的 recordID: {record_id}")
        
        # 移除前綴
        id_without_prefix = record_id[len(ID_CONFIG['record_prefix']):]
        
        if len(id_without_prefix) != 14:  # 8(date) + 2(session) + 2(action) + 2(swing)
            raise ValueError(f"recordID 長度不正確: {record_id}")
        
        date_part = id_without_prefix[:8]
        session = int(id_without_prefix[8:10])
        action = int(id_without_prefix[10:12])
        swing = int(id_without_prefix[12:14])
        
        # 格式化日期
        date_formatted = f"{date_part[:4]}-{date_part[4:6]}-{date_part[6:8]}"
        
        return {
            'date': date_formatted,
            'date_raw': date_part,
            'session': session,
            'action': action,
            'swing': swing
        }
    
    @staticmethod
    def parse_ball_id(ball_id: str) -> dict:
        """
        解析 ballID
        Args:
            ball_id: ballID (例如: "ball20251110010203")
        Returns:
            包含 date, session, action, swing 的字典
        """
        if not ball_id.startswith(ID_CONFIG['ball_prefix']):
            raise ValueError(f"無效的 ballID: {ball_id}")
        
        # 移除前綴後,剩餘部分與 recordID 相同
        id_without_prefix = ball_id[len(ID_CONFIG['ball_prefix']):]
        
        if len(id_without_prefix) != 14:
            raise ValueError(f"ballID 長度不正確: {ball_id}")
        
        date_part = id_without_prefix[:8]
        session = int(id_without_prefix[8:10])
        action = int(id_without_prefix[10:12])
        swing = int(id_without_prefix[12:14])
        
        date_formatted = f"{date_part[:4]}-{date_part[4:6]}-{date_part[6:8]}"
        
        return {
            'date': date_formatted,
            'date_raw': date_part,
            'session': session,
            'action': action,
            'swing': swing
        }


# utils/image_loader.py
"""
圖片載入工具
處理從URL載入並調整圖片
"""

import requests
from io import BytesIO
from PIL import Image, ImageTk
from typing import Optional
import re


def convert_drive_url(url: str) -> str:
    """
    將 Google Drive 分享連結轉換為可直接顯示的格式
    Args:
        url: Google Drive 分享連結
    Returns:
        直接存取的URL
    """
    match = re.search(r'/d/([a-zA-Z0-9_-]+)', url)
    if match:
        file_id = match.group(1)
        return f"https://drive.google.com/uc?export=view&id={file_id}"
    return url


def load_image_from_url(url: str, max_width: int = 500, 
                       max_height: int = 400, 
                       timeout: int = 10) -> Optional[ImageTk.PhotoImage]:
    """
    從網址載入圖片並調整大小
    Args:
        url: 圖片URL
        max_width: 最大寬度
        max_height: 最大高度
        timeout: 超時時間(秒)
    Returns:
        ImageTk.PhotoImage 或 None
    """
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        image_data = BytesIO(response.content)
        image = Image.open(image_data)
        
        # 計算縮放比例以保持寬高比
        width_ratio = max_width / image.width
        height_ratio = max_height / image.height
        ratio = min(width_ratio, height_ratio)
        
        # 只在圖片太大時才縮放
        if ratio < 1:
            new_width = int(image.width * ratio)
            new_height = int(image.height * ratio)
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return ImageTk.PhotoImage(image)
        
    except requests.Timeout:
        print(f"圖片載入超時: {url}")
        return None
    except requests.RequestException as e:
        print(f"網路請求失敗: {e}")
        return None
    except Exception as e:
        print(f"圖片載入失敗: {e}")
        return None


# utils/__init__.py
"""
工具模組初始化
"""

from .id_generator import IDGenerator
from .image_loader import convert_drive_url, load_image_from_url
# from .imu_analysis import *  # 下一個文件
# from .data_processing import *  # 下一個文件

__all__ = [
    'IDGenerator',
    'convert_drive_url',
    'load_image_from_url'
]