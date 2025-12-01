# utils/imu_analysis.py
"""
IMU 數據分析核心模組
處理九軸感測器數據的解析、濾波和指標計算
"""

import numpy as np
from scipy import signal
from typing import Dict, Tuple
from config import IMU_CONFIG


class IMUAnalyzer:
    """IMU 數據分析器"""
    
    def __init__(self):
        """初始化分析器"""
        self.sampling_rate = IMU_CONFIG['sampling_rate']
        self.accelerometer_range = IMU_CONFIG['accelerometer_range']
        self.gyroscope_range = IMU_CONFIG['gyroscope_range']
        self.gravity = IMU_CONFIG['gravity']
        
        # 濾波器參數
        filter_config = IMU_CONFIG['filter']
        self.cutoff_frequency = filter_config['cutoff_frequency']
        self.filter_order = filter_config['filter_order']
        self.filter_type = filter_config['filter_type']
    
    def parse_imu_txt(self, file_path: str) -> np.ndarray:
        """
        解析 IMU txt 文件
        Args:
            file_path: 文件路徑
        Returns:
            numpy array: shape (n_samples, 6) - [ax, ay, az, gx, gy, gz]
        Raises:
            ValueError: 如果文件格式錯誤或沒有有效數據
        """
        data = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    s = line.strip()
                    
                    # 跳過空行和標題行
                    if not s:
                        continue
                    if s.lower().startswith(('data quantity', 'accelerometer', 'gyroscope')):
                        continue
                    
                    # 解析數據行
                    parts = s.replace(',', ' ').split()
                    nums = []
                    
                    for p in parts[:6]:
                        try:
                            nums.append(float(p))
                        except ValueError:
                            nums.append(np.nan)
                    
                    # 確保有6個數值且不全是 NaN
                    if len(nums) >= 6 and not all(np.isnan(nums[:6])):
                        ax, ay, az, gx, gy, gz = nums[:6]
                        data.append([ax, ay, az, gx, gy, gz])
            
            if not data:
                raise ValueError("解析失敗: 沒有可用數據")
            
            return np.array(data, dtype=float)
            
        except Exception as e:
            raise ValueError(f"文件解析錯誤: {str(e)}")
    
    def butterworth_filter(self, data: np.ndarray, cutoff: float = None, 
                          fs: float = None, order: int = None, 
                          filter_type: str = None) -> np.ndarray:
        """
        Butterworth 濾波器
        Args:
            data: 輸入數據
            cutoff: 截止頻率 (Hz)
            fs: 採樣率 (Hz)
            order: 濾波器階數
            filter_type: 濾波器類型 ('low', 'high', 'band')
        Returns:
            濾波後的數據
        """
        # 使用預設值
        cutoff = cutoff or self.cutoff_frequency
        fs = fs or self.sampling_rate
        order = order or self.filter_order
        filter_type = filter_type or self.filter_type
        
        nyquist = fs / 2
        normal_cutoff = cutoff / nyquist
        
        # 設計濾波器
        b, a = signal.butter(order, normal_cutoff, btype=filter_type, analog=False)
        
        # 應用濾波器 (零相位濾波)
        return signal.filtfilt(b, a, data)
    
    def estimate_gravity_vector(self, acc_data: np.ndarray, 
                               fs: float = None) -> np.ndarray:
        """
        估計重力向量
        在靜止或低活動區間估計重力方向
        Args:
            acc_data: 加速度數據 (n_samples, 3)
            fs: 採樣率
        Returns:
            重力向量 (3,)
        """
        fs = fs or self.sampling_rate
        g = self.gravity
        
        acc_mag = np.linalg.norm(acc_data, axis=1)
        static_candidates = []
        window_size = max(1, int(fs * 0.1))  # 0.1秒窗口
        
        # 尋找靜止區間
        for i in range(window_size, len(acc_data) - window_size):
            window_acc = acc_data[i-window_size:i+window_size]
            window_mag = acc_mag[i-window_size:i+window_size]
            
            mag_mean = np.mean(window_mag)
            mag_std = np.std(window_mag)
            
            # 判斷是否為靜止狀態
            if abs(mag_mean - g) < 1.0 and mag_std < 0.5:
                static_candidates.extend(range(i-window_size//2, i+window_size//2))
        
        # 使用靜止區間估計重力
        if len(static_candidates) > 20:
            static_indices = np.unique(static_candidates)
            gravity_vector = np.mean(acc_data[static_indices], axis=0)
        else:
            # 如果沒有足夠的靜止區間,使用前10%的數據
            early_samples = max(1, int(len(acc_data) * 0.1))
            gravity_vector = np.mean(acc_data[:early_samples], axis=0)
        
        # 標準化到重力大小
        gravity_magnitude = np.linalg.norm(gravity_vector)
        if gravity_magnitude > 0:
            gravity_vector = gravity_vector * (g / gravity_magnitude)
        
        return gravity_vector
    
    def compute_metrics(self, file_path: str) -> Dict[str, float]:
        """
        計算訓練指標
        使用簡化方法,基於原始數據直接計算,避免複雜的速度積分
        
        Args:
            file_path: IMU 數據文件路徑
        Returns:
            包含各項指標的字典:
            - avg_acceleration: 平均加速度 (m/s²)
            - max_acceleration: 最大加速度 (m/s²)
            - avg_speed: 平均速度 (km/h)
            - max_speed: 最快速度 (km/h)
        """
        fs = self.sampling_rate
        range_g = self.accelerometer_range
        
        # 解析數據
        raw = self.parse_imu_txt(file_path)
        ax, ay, az = raw[:, 0], raw[:, 1], raw[:, 2]
        gx, gy, gz = raw[:, 3], raw[:, 4], raw[:, 5]
        
        # 加速度轉換 (原始值 -> m/s²)
        scale = (range_g * self.gravity) / 32768.0
        acc_ms2 = np.column_stack([ax * scale, ay * scale, az * scale])
        
        # 陀螺儀轉換 (原始值 -> deg/s)
        gyro_scale = self.gyroscope_range / 32768.0
        gyro_data = np.column_stack([gx * gyro_scale, gy * gyro_scale, gz * gyro_scale])
        
        # === 方法1: 基於加速度的分析 (更可靠) ===
        
        # 去除重力
        gravity_vector = self.estimate_gravity_vector(acc_ms2, fs)
        acc_no_gravity = acc_ms2 - gravity_vector
        
        # 輕度濾波 - 保留撞擊特徵
        acc_filtered = np.column_stack([
            self.butterworth_filter(acc_no_gravity[:, 0], 10, fs),
            self.butterworth_filter(acc_no_gravity[:, 1], 10, fs),
            self.butterworth_filter(acc_no_gravity[:, 2], 10, fs)
        ])
        
        # 計算加速度大小
        acc_mag = np.linalg.norm(acc_filtered, axis=1)
        
        # 找到高活動區間 (真正的撞擊動作)
        threshold = np.percentile(acc_mag, 75)  # 75百分位
        high_activity = acc_mag > threshold
        
        if np.sum(high_activity) > 5:
            active_acc = acc_mag[high_activity]
        else:
            active_acc = acc_mag
        
        # 使用中位數和百分位數 - 最穩健的統計方法
        avg_acc = float(np.median(active_acc))
        max_acc = float(np.percentile(active_acc, 98))
        
        # === 方法2: 基於陀螺儀的旋轉速度 (輔助指標) ===
        
        gyro_mag = np.linalg.norm(gyro_data, axis=1)
        
        # 找高旋轉區間
        gyro_threshold = np.percentile(gyro_mag, 75)
        high_rotation = gyro_mag > gyro_threshold
        
        if np.sum(high_rotation) > 5:
            active_gyro = gyro_mag[high_rotation]
        else:
            active_gyro = gyro_mag
        
        # 角速度轉線速度: v = ω * r
        # deg/s -> rad/s -> m/s
        arm_length = 0.6  # 手臂長度 (米)
        
        avg_angular_vel = np.median(active_gyro)  # deg/s
        max_angular_vel = np.percentile(active_gyro, 98)  # deg/s
        
        avg_speed_from_gyro = (avg_angular_vel * np.pi / 180) * arm_length
        max_speed_from_gyro = (max_angular_vel * np.pi / 180) * arm_length
        
        # === 方法3: 簡化的速度估算 (基於加速度峰值) ===
        
        # 假設加速度在 Δt 時間內作用產生速度變化
        # v ≈ a * Δt, 其中 Δt 是撞擊持續時間 (約0.1秒)
        swing_duration = 0.1  # 秒
        avg_speed_from_acc = avg_acc * swing_duration
        max_speed_from_acc = max_acc * swing_duration
        
        # === 綜合兩種方法 ===
        
        # 取陀螺儀和加速度估算的平均值
        avg_speed = (avg_speed_from_gyro + avg_speed_from_acc) / 2
        max_speed = (max_speed_from_gyro + max_speed_from_acc) / 2
        
        return {
            "avg_acceleration": round(avg_acc, 2),           # m/s²
            "max_acceleration": round(max_acc, 2),           # m/s²
            "avg_speed": round(avg_speed * 3.6, 2),         # km/h
            "max_speed": round(max_speed * 3.6, 2),         # km/h
        }
    
    def analyze_file(self, file_path: str, verbose: bool = False) -> Dict:
        """
        完整分析一個 IMU 文件
        Args:
            file_path: 文件路徑
            verbose: 是否輸出詳細信息
        Returns:
            分析結果字典
        """
        try:
            if verbose:
                print(f"正在分析: {file_path}")
            
            metrics = self.compute_metrics(file_path)
            
            if verbose:
                print("分析完成:")
                print(f"  平均加速度: {metrics['avg_acceleration']} m/s²")
                print(f"  最大加速度: {metrics['max_acceleration']} m/s²")
                print(f"  平均速度: {metrics['avg_speed']} km/h")
                print(f"  最快速度: {metrics['max_speed']} km/h")
            
            return {
                'success': True,
                'metrics': metrics,
                'file_path': file_path
            }
            
        except Exception as e:
            if verbose:
                print(f"分析失敗: {str(e)}")
            
            return {
                'success': False,
                'error': str(e),
                'file_path': file_path
            }


# 便捷函數
def analyze_imu_file(file_path: str, verbose: bool = False) -> Dict:
    """
    便捷函數: 分析單個 IMU 文件
    Args:
        file_path: 文件路徑
        verbose: 是否輸出詳細信息
    Returns:
        分析結果
    """
    analyzer = IMUAnalyzer()
    return analyzer.analyze_file(file_path, verbose)


def compute_metrics(file_path: str) -> Dict[str, float]:
    """
    便捷函數: 計算指標 (保持向後兼容)
    Args:
        file_path: 文件路徑
    Returns:
        指標字典
    """
    analyzer = IMUAnalyzer()
    return analyzer.compute_metrics(file_path)


if __name__ == "__main__":
    # 測試代碼
    print("IMU Analysis Module - Test")
    print("=" * 50)
    
    # 測試配置
    analyzer = IMUAnalyzer()
    print(f"採樣率: {analyzer.sampling_rate} Hz")
    print(f"加速度範圍: ±{analyzer.accelerometer_range} g")
    print(f"陀螺儀範圍: ±{analyzer.gyroscope_range} deg/s")
    print(f"濾波器截止頻率: {analyzer.cutoff_frequency} Hz")
    
    # 如果有測試文件,可以這樣測試:
    # result = analyze_imu_file("test_data.txt", verbose=True)
    # if result['success']:
    #     print("測試成功!")
    # else:
    #     print(f"測試失敗: {result['error']}")