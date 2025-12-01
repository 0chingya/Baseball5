# pages/__init__.py
"""
頁面模組初始化
導出所有頁面類
"""

from .base_page import BasePage
from .login_page import LoginPage
from .register_page import RegisterPage
from .home_page import HomePage
from .offline_training_page import OfflineTrainingPage
from .realtime_page import RealtimePage
from .upload_analysis_page import UploadAnalysisPage
from .offline_data_upload_page import OfflineDataUploadPage
from .ball_speed_upload_page import BallSpeedUploadPage
from .overall_report_page import OverallReportPage
from .history_page import HistoryPage
from .detail_page import DetailPage

__all__ = [
    'BasePage',
    'LoginPage',
    'RegisterPage',
    'HomePage',
    'OfflineTrainingPage',
    'RealtimePage',
    'UploadAnalysisPage',
    'OfflineDataUploadPage',
    'BallSpeedUploadPage',
    'OverallReportPage',
    'HistoryPage',
    'DetailPage'
]

"""
from .offline_training_page import OfflineTrainingPage
from .realtime_page import RealtimePage
"""

if __name__ == "__main__":
    print("OfflineTrainingPage and RealtimePage modules loaded successfully")