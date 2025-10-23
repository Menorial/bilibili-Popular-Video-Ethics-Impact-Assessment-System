import os
import json
import logging
import time
import random
from typing import Dict, List, Any, Optional
from datetime import datetime

# 配置日志
def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    配置并返回一个日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        
    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 检查是否已经有处理器，避免重复添加
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 确保日志目录存在
        os.makedirs('logs', exist_ok=True)
        
        # 文件处理器
        file_handler = logging.FileHandler(f'logs/{name}_{datetime.now().strftime("%Y%m%d")}.log')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def save_json(data: Any, file_path: str, ensure_dir: bool = True) -> bool:
    """
    保存数据到JSON文件
    
    Args:
        data: 要保存的数据
        file_path: 文件路径
        ensure_dir: 是否确保目录存在
        
    Returns:
        是否成功保存
    """
    try:
        # 确保目录存在
        if ensure_dir:
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logging.error(f"保存JSON文件失败 ({file_path}): {str(e)}")
        return False

def load_json(file_path: str) -> Optional[Any]:
    """
    从JSON文件加载数据
    
    Args:
        file_path: 文件路径
        
    Returns:
        加载的数据或None（如果加载失败）
    """
    try:
        if not os.path.exists(file_path):
            logging.warning(f"文件不存在: {file_path}")
            return None
            
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"加载JSON文件失败 ({file_path}): {str(e)}")
        return None

def get_timestamp() -> str:
    """返回当前时间戳字符串"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def get_random_delay(min_delay: float = 1.0, max_delay: float = 3.0) -> float:
    """
    获取随机延迟时间（秒）
    
    Args:
        min_delay: 最小延迟
        max_delay: 最大延迟
        
    Returns:
        随机延迟时间
    """
    return random.uniform(min_delay, max_delay)

def delay_with_backoff(retry_count: int, base_delay: float = 2.0, max_delay: float = 60.0) -> float:
    """
    计算指数退避延迟时间
    
    Args:
        retry_count: 当前重试次数
        base_delay: 基础延迟时间
        max_delay: 最大延迟时间
        
    Returns:
        延迟时间
    """
    delay = min(base_delay * (2 ** retry_count), max_delay)
    jitter = random.uniform(0, 0.1 * delay)
    return delay + jitter

def format_time_duration(seconds: float) -> str:
    """
    格式化时间持续时间
    
    Args:
        seconds: 秒数
        
    Returns:
        格式化后的时间字符串
    """
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    
    if hours > 0:
        return f"{int(hours)}小时{int(minutes)}分钟{int(seconds)}秒"
    elif minutes > 0:
        return f"{int(minutes)}分钟{int(seconds)}秒"
    else:
        return f"{seconds:.2f}秒"

def format_number(number: int) -> str:
    """
    格式化大数字，使其更易读
    
    Args:
        number: 数字
        
    Returns:
        格式化后的字符串
    """
    if number >= 100000000:  # 亿
        return f"{number/100000000:.2f}亿"
    elif number >= 10000:  # 万
        return f"{number/10000:.2f}万"
    else:
        return str(number)

def get_student_id() -> str:
    """获取学号水印"""
    return "2022591875" 