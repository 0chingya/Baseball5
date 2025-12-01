# database/firebase_handler.py
"""
Firebase 資料庫實現
使用 Firestore 作為資料庫
"""

from typing import Dict, List, Optional, Any
from .base_db import BaseDatabaseHandler


class FirebaseHandler(BaseDatabaseHandler):
    """Firebase 資料庫處理器"""
    
    def __init__(self, config: Dict[str, str]):
        """
        初始化 Firebase 連接
        Args:
            config: Firebase 配置字典
        """
        self.config = config
        self.db = None
        self.firebase_app = None
        
        # 集合名稱
        self.users_collection_name = 'users'
        self.records_collection_name = 'training_records'
        self.balls_collection_name = 'ball_records'
    
    def connect(self) -> bool:
        """建立資料庫連接"""
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
            
            # 檢查是否已經初始化
            try:
                self.firebase_app = firebase_admin.get_app()
                print("✓ Firebase 已初始化,重用現有連接")
            except ValueError:
                # 尚未初始化,建立新連接
                
                # 方法1: 使用服務帳戶 JSON 文件
                if 'service_account_path' in self.config:
                    cred = credentials.Certificate(self.config['service_account_path'])
                    self.firebase_app = firebase_admin.initialize_app(cred)
                
                # 方法2: 使用配置字典
                elif 'project_id' in self.config:
                    cred = credentials.Certificate({
                        "type": "service_account",
                        "project_id": self.config['project_id'],
                        "private_key_id": self.config.get('private_key_id', ''),
                        "private_key": self.config.get('private_key', '').replace('\\n', '\n'),
                        "client_email": self.config.get('client_email', ''),
                        "client_id": self.config.get('client_id', ''),
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                        "client_x509_cert_url": self.config.get('client_x509_cert_url', '')
                    })
                    self.firebase_app = firebase_admin.initialize_app(cred)
                
                else:
                    print("✗ Firebase 配置不完整")
                    return False
            
            # 取得 Firestore 資料庫實例
            self.db = firestore.client()
            
            # 測試連接
            # 嘗試讀取一個不存在的文檔來驗證連接
            test_ref = self.db.collection('_connection_test').document('test')
            test_ref.get()
            
            print(f"✓ 成功連接到 Firebase Firestore")
            return True
            
        except ImportError:
            print("✗ Firebase Admin SDK 未安裝")
            print("請執行: pip install firebase-admin")
            return False
        except Exception as e:
            print(f"✗ Firebase 連接失敗: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def disconnect(self):
        """關閉資料庫連接"""
        # Firebase Admin SDK 不需要顯式關閉連接
        # 連接會在應用結束時自動關閉
        print("Firebase 連接已關閉")
    
    # ============ User 相關操作 ============
    
    def create_user(self, account: str, password: str, username: str) -> Optional[str]:
        """建立新使用者"""
        try:
            users_ref = self.db.collection(self.users_collection_name)
            
            # 檢查帳號是否已存在
            query = users_ref.where('account', '==', account).limit(1).get()
            if len(list(query)) > 0:
                print(f"帳號 {account} 已存在")
                return None
            
            # 生成新的 userID
            last_user = users_ref.order_by('userID', direction='DESCENDING').limit(1).get()
            last_user_list = list(last_user)
            
            if last_user_list:
                last_num = int(last_user_list[0].to_dict()['userID'].replace('user', ''))
                user_id = f"user{last_num + 1}"
            else:
                user_id = "user1"
            
            # 建立使用者文檔
            user_data = {
                "account": account,
                "password": password,
                "username": username,
                "userID": user_id
            }
            
            # 使用 userID 作為文檔 ID
            users_ref.document(user_id).set(user_data)
            
            print(f"✓ 使用者建立成功: {user_id}")
            return user_id
            
        except Exception as e:
            print(f"✗ 建立使用者失敗: {e}")
            return None
    
    def get_user_by_account(self, account: str) -> Optional[Dict[str, Any]]:
        """根據帳號查詢使用者"""
        try:
            users_ref = self.db.collection(self.users_collection_name)
            query = users_ref.where('account', '==', account).limit(1).get()
            
            results = list(query)
            if results:
                return results[0].to_dict()
            return None
            
        except Exception as e:
            print(f"✗ 查詢使用者失敗: {e}")
            return None
    
    def authenticate_user(self, account: str, password: str) -> Optional[Dict[str, Any]]:
        """驗證使用者登入"""
        try:
            users_ref = self.db.collection(self.users_collection_name)
            query = users_ref.where('account', '==', account).where('password', '==', password).limit(1).get()
            
            results = list(query)
            if results:
                return results[0].to_dict()
            return None
            
        except Exception as e:
            print(f"✗ 驗證使用者失敗: {e}")
            return None
    
    def get_last_user_id(self) -> Optional[str]:
        """取得最後一個使用者ID"""
        try:
            users_ref = self.db.collection(self.users_collection_name)
            query = users_ref.order_by('userID', direction='DESCENDING').limit(1).get()
            
            results = list(query)
            if results:
                return results[0].to_dict()['userID']
            return None
            
        except Exception as e:
            print(f"✗ 取得最後使用者ID失敗: {e}")
            return None
    
    # ============ Record 相關操作 ============
    
    def create_record(self, record_data: Dict[str, Any]) -> bool:
        """建立訓練記錄"""
        try:
            records_ref = self.db.collection(self.records_collection_name)
            record_id = record_data['recordID']
            
            # 使用 recordID 作為文檔 ID
            records_ref.document(record_id).set(record_data)
            
            print(f"✓ 訓練記錄建立成功: {record_id}")
            return True
            
        except Exception as e:
            print(f"✗ 建立訓練記錄失敗: {e}")
            return False
    
    def get_record_by_id(self, record_id: str) -> Optional[Dict[str, Any]]:
        """根據recordID查詢記錄"""
        try:
            records_ref = self.db.collection(self.records_collection_name)
            doc = records_ref.document(record_id).get()
            
            if doc.exists:
                return doc.to_dict()
            return None
            
        except Exception as e:
            print(f"✗ 查詢記錄失敗: {e}")
            return None
    
    def get_user_records(self, user_id: str, sort_by: str = "date", 
                        ascending: bool = False) -> List[Dict[str, Any]]:
        """取得使用者所有訓練記錄"""
        try:
            from google.cloud.firestore import Query
            
            records_ref = self.db.collection(self.records_collection_name)
            
            # 建立查詢
            query = records_ref.where('userID', '==', user_id)
            
            # 排序
            direction = Query.ASCENDING if ascending else Query.DESCENDING
            query = query.order_by(sort_by, direction=direction)
            
            # 執行查詢
            results = query.get()
            
            records = []
            for doc in results:
                records.append(doc.to_dict())
            
            return records
            
        except Exception as e:
            print(f"✗ 取得使用者記錄失敗: {e}")
            return []
    
    def update_record(self, record_id: str, update_data: Dict[str, Any]) -> bool:
        """更新訓練記錄"""
        try:
            records_ref = self.db.collection(self.records_collection_name)
            doc_ref = records_ref.document(record_id)
            
            # 檢查文檔是否存在
            if not doc_ref.get().exists:
                return False
            
            doc_ref.update(update_data)
            return True
            
        except Exception as e:
            print(f"✗ 更新記錄失敗: {e}")
            return False
    
    def delete_record(self, record_id: str) -> bool:
        """刪除訓練記錄"""
        try:
            records_ref = self.db.collection(self.records_collection_name)
            doc_ref = records_ref.document(record_id)
            
            # 檢查文檔是否存在
            if not doc_ref.get().exists:
                return False
            
            doc_ref.delete()
            return True
            
        except Exception as e:
            print(f"✗ 刪除記錄失敗: {e}")
            return False
    
    # ============ Ball 相關操作 ============
    
    def create_ball_record(self, ball_data: Dict[str, Any]) -> bool:
        """建立球速記錄"""
        try:
            balls_ref = self.db.collection(self.balls_collection_name)
            ball_id = ball_data['ballID']
            
            # 使用 ballID 作為文檔 ID
            balls_ref.document(ball_id).set(ball_data)
            
            print(f"✓ 球速記錄建立成功: {ball_id}")
            return True
            
        except Exception as e:
            print(f"✗ 建立球速記錄失敗: {e}")
            return False
    
    def get_ball_record_by_id(self, ball_id: str) -> Optional[Dict[str, Any]]:
        """根據ballID查詢球速記錄"""
        try:
            balls_ref = self.db.collection(self.balls_collection_name)
            doc = balls_ref.document(ball_id).get()
            
            if doc.exists:
                return doc.to_dict()
            return None
            
        except Exception as e:
            print(f"✗ 查詢球速記錄失敗: {e}")
            return None
    
    def get_user_ball_records(self, user_id: str) -> List[Dict[str, Any]]:
        """取得使用者所有球速記錄"""
        try:
            balls_ref = self.db.collection(self.balls_collection_name)
            query = balls_ref.where('userID', '==', user_id)
            results = query.get()
            
            balls = []
            for doc in results:
                balls.append(doc.to_dict())
            
            return balls
            
        except Exception as e:
            print(f"✗ 取得球速記錄失敗: {e}")
            return []
    
    def update_ball_record(self, ball_id: str, update_data: Dict[str, Any]) -> bool:
        """更新球速記錄"""
        try:
            balls_ref = self.db.collection(self.balls_collection_name)
            doc_ref = balls_ref.document(ball_id)
            
            # 檢查文檔是否存在
            if not doc_ref.get().exists:
                return False
            
            doc_ref.update(update_data)
            return True
            
        except Exception as e:
            print(f"✗ 更新球速記錄失敗: {e}")
            return False
    
    def delete_ball_record(self, ball_id: str) -> bool:
        """刪除球速記錄"""
        try:
            balls_ref = self.db.collection(self.balls_collection_name)
            doc_ref = balls_ref.document(ball_id)
            
            # 檢查文檔是否存在
            if not doc_ref.get().exists:
                return False
            
            doc_ref.delete()
            return True
            
        except Exception as e:
            print(f"✗ 刪除球速記錄失敗: {e}")
            return False
    
    # ============ 統計查詢 ============
    
    def get_training_statistics(self, user_id: str, 
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None) -> Dict[str, Any]:
        """取得訓練統計數據"""
        try:
            records_ref = self.db.collection(self.records_collection_name)
            
            # 建立查詢
            query = records_ref.where('userID', '==', user_id)
            
            if start_date:
                query = query.where('date', '>=', start_date)
            if end_date:
                query = query.where('date', '<=', end_date)
            
            # 執行查詢
            results = list(query.get())
            
            if not results:
                return {"total_records": 0}
            
            # 轉換為字典列表
            records = [doc.to_dict() for doc in results]
            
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


if __name__ == "__main__":
    # 測試代碼
    print("FirebaseHandler module loaded successfully")
    print("\n使用範例:")
    print("handler = FirebaseHandler(config)")
    print("handler.connect()")