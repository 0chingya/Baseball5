# database/__init__.py
"""
資料庫模組初始化
根據配置選擇使用哪種資料庫
"""

from .base_db import BaseDatabaseHandler
from .mongodb_handler import MongoDBHandler
from .firebase_handler import FirebaseHandler

__all__ = ['BaseDatabaseHandler', 'MongoDBHandler', 'FirebaseHandler']