# database/base_db.py
"""
資料庫抽象基類
定義所有資料庫操作的接口,確保不同資料庫實現相同的方法
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any


class BaseDatabaseHandler(ABC):
    """資料庫處理器抽象基類"""
    
    @abstractmethod
    def connect(self) -> bool:
        """建立資料庫連接"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """關閉資料庫連接"""
        pass
    
    # ============ User 相關操作 ============
    
    @abstractmethod
    def create_user(self, account: str, password: str, username: str) -> Optional[str]:
        """
        建立新使用者
        Returns: userID 或 None (如果失敗)
        """
        pass
    
    @abstractmethod
    def get_user_by_account(self, account: str) -> Optional[Dict[str, Any]]:
        """根據帳號查詢使用者"""
        pass
    
    @abstractmethod
    def authenticate_user(self, account: str, password: str) -> Optional[Dict[str, Any]]:
        """驗證使用者登入"""
        pass
    
    @abstractmethod
    def get_last_user_id(self) -> Optional[str]:
        """取得最後一個使用者ID"""
        pass
    
    # ============ Record 相關操作 ============
    
    @abstractmethod
    def create_record(self, record_data: Dict[str, Any]) -> bool:
        """建立訓練記錄"""
        pass
    
    @abstractmethod
    def get_record_by_id(self, record_id: str) -> Optional[Dict[str, Any]]:
        """根據recordID查詢記錄"""
        pass
    
    @abstractmethod
    def get_user_records(self, user_id: str, sort_by: str = "date", 
                        ascending: bool = False) -> List[Dict[str, Any]]:
        """
        取得使用者所有訓練記錄
        Args:
            user_id: 使用者ID
            sort_by: 排序欄位
            ascending: 是否升序
        """
        pass
    
    @abstractmethod
    def update_record(self, record_id: str, update_data: Dict[str, Any]) -> bool:
        """更新訓練記錄"""
        pass
    
    @abstractmethod
    def delete_record(self, record_id: str) -> bool:
        """刪除訓練記錄"""
        pass
    
    # ============ Ball 相關操作 ============
    
    @abstractmethod
    def create_ball_record(self, ball_data: Dict[str, Any]) -> bool:
        """建立球速記錄"""
        pass
    
    @abstractmethod
    def get_ball_record_by_id(self, ball_id: str) -> Optional[Dict[str, Any]]:
        """根據ballID查詢球速記錄"""
        pass
    
    @abstractmethod
    def get_user_ball_records(self, user_id: str) -> List[Dict[str, Any]]:
        """取得使用者所有球速記錄"""
        pass
    
    @abstractmethod
    def update_ball_record(self, ball_id: str, update_data: Dict[str, Any]) -> bool:
        """更新球速記錄"""
        pass
    
    @abstractmethod
    def delete_ball_record(self, ball_id: str) -> bool:
        """刪除球速記錄"""
        pass
    
    # ============ 統計查詢 ============
    
    @abstractmethod
    def get_training_statistics(self, user_id: str, 
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        取得訓練統計數據
        Returns: 包含平均值、最大值、最小值等統計資訊
        """
        pass


# database/__init__.py
"""
資料庫模組初始化
根據配置選擇使用哪種資料庫
"""

from .base_db import BaseDatabaseHandler
from .mongodb_handler import MongoDBHandler
from .firebase_handler import FirebaseHandler

__all__ = ['BaseDatabaseHandler', 'MongoDBHandler', 'FirebaseHandler']