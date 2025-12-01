# database/mongodb_handler.py
"""
MongoDB 資料庫實現
實現 BaseDatabaseHandler 定義的所有接口
"""

from typing import Dict, List, Optional, Any
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from .base_db import BaseDatabaseHandler


class MongoDBHandler(BaseDatabaseHandler):
    """MongoDB 資料庫處理器"""
    
    def __init__(self, mongo_uri: str, database_name: str = '5baseball'):
        """
        初始化MongoDB連接
        Args:
            mongo_uri: MongoDB連接字串
            database_name: 資料庫名稱
        """
        self.mongo_uri = mongo_uri
        self.database_name = database_name
        self.client = None
        self.db = None
        self.users_collection = None
        self.records_collection = None
        self.balls_collection = None
    
    def connect(self) -> bool:
        """建立資料庫連接"""
        try:
            self.client = MongoClient(self.mongo_uri)
            # 測試連接
            self.client.admin.command('ping')
            
            self.db = self.client[self.database_name]
            self.users_collection = self.db['5baseball_user']
            self.records_collection = self.db['5baseball_record']
            self.balls_collection = self.db['5baseball_ball']
            
            print(f"✓ 成功連接到 MongoDB: {self.database_name}")
            return True
            
        except ConnectionFailure as e:
            print(f"✗ MongoDB 連接失敗: {e}")
            return False
        except Exception as e:
            print(f"✗ 未預期的錯誤: {e}")
            return False
    
    def disconnect(self):
        """關閉資料庫連接"""
        if self.client:
            self.client.close()
            print("MongoDB 連接已關閉")
    
    # ============ User 相關操作 ============
    
    def create_user(self, account: str, password: str, username: str) -> Optional[str]:
        """建立新使用者"""
        try:
            # 檢查帳號是否已存在
            if self.users_collection.find_one({"account": account}):
                print(f"帳號 {account} 已存在")
                return None
            
            # 生成新的 userID
            last_user = self.users_collection.find_one(sort=[("userID", DESCENDING)])
            if last_user:
                last_num = int(last_user['userID'].replace('user', ''))
                user_id = f"user{last_num + 1}"
            else:
                user_id = "user1"
            
            # 建立使用者
            user_data = {
                "account": account,
                "password": password,
                "username": username,
                "userID": user_id
            }
            
            self.users_collection.insert_one(user_data)
            print(f"✓ 使用者建立成功: {user_id}")
            return user_id
            
        except Exception as e:
            print(f"✗ 建立使用者失敗: {e}")
            return None
    
    def get_user_by_account(self, account: str) -> Optional[Dict[str, Any]]:
        """根據帳號查詢使用者"""
        try:
            user = self.users_collection.find_one({"account": account})
            if user:
                user.pop('_id', None)  # 移除 MongoDB 的 _id
            return user
        except Exception as e:
            print(f"✗ 查詢使用者失敗: {e}")
            return None
    
    def authenticate_user(self, account: str, password: str) -> Optional[Dict[str, Any]]:
        """驗證使用者登入"""
        try:
            user = self.users_collection.find_one({
                "account": account,
                "password": password
            })
            if user:
                user.pop('_id', None)
            return user
        except Exception as e:
            print(f"✗ 驗證使用者失敗: {e}")
            return None
    
    def get_last_user_id(self) -> Optional[str]:
        """取得最後一個使用者ID"""
        try:
            last_user = self.users_collection.find_one(sort=[("userID", DESCENDING)])
            return last_user['userID'] if last_user else None
        except Exception as e:
            print(f"✗ 取得最後使用者ID失敗: {e}")
            return None
    
    # ============ Record 相關操作 ============
    
    def create_record(self, record_data: Dict[str, Any]) -> bool:
        """建立訓練記錄"""
        try:
            self.records_collection.insert_one(record_data)
            print(f"✓ 訓練記錄建立成功: {record_data.get('recordID')}")
            return True
        except Exception as e:
            print(f"✗ 建立訓練記錄失敗: {e}")
            return False
    
    def get_record_by_id(self, record_id: str) -> Optional[Dict[str, Any]]:
        """根據recordID查詢記錄"""
        try:
            record = self.records_collection.find_one({"recordID": record_id})
            if record:
                record.pop('_id', None)
            return record
        except Exception as e:
            print(f"✗ 查詢記錄失敗: {e}")
            return None
    
    def get_user_records(self, user_id: str, sort_by: str = "date", 
                        ascending: bool = False) -> List[Dict[str, Any]]:
        """取得使用者所有訓練記錄"""
        try:
            sort_order = ASCENDING if ascending else DESCENDING
            cursor = self.records_collection.find({"userID": user_id}).sort(sort_by, sort_order)
            
            records = []
            for record in cursor:
                record.pop('_id', None)
                records.append(record)
            
            return records
        except Exception as e:
            print(f"✗ 取得使用者記錄失敗: {e}")
            return []
    
    def update_record(self, record_id: str, update_data: Dict[str, Any]) -> bool:
        """更新訓練記錄"""
        try:
            result = self.records_collection.update_one(
                {"recordID": record_id},
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"✗ 更新記錄失敗: {e}")
            return False
    
    def delete_record(self, record_id: str) -> bool:
        """刪除訓練記錄"""
        try:
            result = self.records_collection.delete_one({"recordID": record_id})
            return result.deleted_count > 0
        except Exception as e:
            print(f"✗ 刪除記錄失敗: {e}")
            return False
    
    # ============ Ball 相關操作 ============
    
    def create_ball_record(self, ball_data: Dict[str, Any]) -> bool:
        """建立球速記錄"""
        try:
            self.balls_collection.insert_one(ball_data)
            print(f"✓ 球速記錄建立成功: {ball_data.get('ballID')}")
            return True
        except Exception as e:
            print(f"✗ 建立球速記錄失敗: {e}")
            return False
    
    def get_ball_record_by_id(self, ball_id: str) -> Optional[Dict[str, Any]]:
        """根據ballID查詢球速記錄"""
        try:
            ball = self.balls_collection.find_one({"ballID": ball_id})
            if ball:
                ball.pop('_id', None)
            return ball
        except Exception as e:
            print(f"✗ 查詢球速記錄失敗: {e}")
            return None
    
    def get_user_ball_records(self, user_id: str) -> List[Dict[str, Any]]:
        """取得使用者所有球速記錄"""
        try:
            cursor = self.balls_collection.find({"userID": user_id})
            
            balls = []
            for ball in cursor:
                ball.pop('_id', None)
                balls.append(ball)
            
            return balls
        except Exception as e:
            print(f"✗ 取得球速記錄失敗: {e}")
            return []
    
    def update_ball_record(self, ball_id: str, update_data: Dict[str, Any]) -> bool:
        """更新球速記錄"""
        try:
            result = self.balls_collection.update_one(
                {"ballID": ball_id},
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"✗ 更新球速記錄失敗: {e}")
            return False
    
    def delete_ball_record(self, ball_id: str) -> bool:
        """刪除球速記錄"""
        try:
            result = self.balls_collection.delete_one({"ballID": ball_id})
            return result.deleted_count > 0
        except Exception as e:
            print(f"✗ 刪除球速記錄失敗: {e}")
            return False
    
    # ============ 統計查詢 ============
    
    def get_training_statistics(self, user_id: str, 
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None) -> Dict[str, Any]:
        """取得訓練統計數據"""
        try:
            # 建立查詢條件
            query = {"userID": user_id}
            if start_date:
                query["date"] = {"$gte": start_date}
            if end_date:
                if "date" in query:
                    query["date"]["$lte"] = end_date
                else:
                    query["date"] = {"$lte": end_date}
            
            # 取得所有符合條件的記錄
            records = list(self.records_collection.find(query))
            
            if not records:
                return {"total_records": 0}
            
            # 計算統計
            total = len(records)
            avg_acc = sum(r['avg_acceleration'] for r in records) / total
            max_acc = max(r['max_acceleration'] for r in records)
            avg_speed = sum(r['avg_speed'] for r in records) / total
            max_speed = max(r['max_speed'] for r in records)
            
            # 日期統計
            dates = sorted(set(r['date'] for r in records))
            
            return {
                "total_records": total,
                "training_days": len(dates),
                "date_range": {
                    "start": dates[0] if dates else None,
                    "end": dates[-1] if dates else None
                },
                "acceleration": {
                    "avg_mean": round(avg_acc, 2),
                    "max": round(max_acc, 2)
                },
                "speed": {
                    "avg_mean": round(avg_speed, 2),
                    "max": round(max_speed, 2)
                }
            }
            
        except Exception as e:
            print(f"✗ 取得統計數據失敗: {e}")
            return {"total_records": 0, "error": str(e)}