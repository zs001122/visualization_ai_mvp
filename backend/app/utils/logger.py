"""
统一的日志系统
支持控制台输出和文件记录
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """带颜色的日志格式化器"""
    
    # ANSI 颜色代码
    COLORS = {
        'DEBUG': '\033[36m',      # 青色
        'INFO': '\033[32m',       # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',      # 红色
        'CRITICAL': '\033[35m',   # 紫色
        'RESET': '\033[0m'        # 重置
    }
    
    def format(self, record):
        # 添加颜色
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
        return super().format(record)


def setup_logger(
    name: str = "visualization_ai",
    level: str = "INFO",
    log_file: Optional[str] = None,
    console: bool = True
) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径，None 表示不写入文件
        console: 是否输出到控制台
        
    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # 清除现有的处理器
    logger.handlers.clear()
    
    # 日志格式
    log_format = '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # 控制台处理器
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_formatter = ColoredFormatter(log_format, datefmt=date_format)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(getattr(logging, level.upper()))
        file_formatter = logging.Formatter(log_format, datefmt=date_format)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


# 全局日志记录器
_logger: Optional[logging.Logger] = None


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 子模块名称，如 "agents.analysis"
        
    Returns:
        日志记录器
    """
    global _logger
    
    if _logger is None:
        # 首次调用时初始化
        log_dir = Path(__file__).parent.parent.parent / "logs"
        log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        _logger = setup_logger(
            name="visualization_ai",
            level="INFO",
            log_file=str(log_file),
            console=True
        )
    
    if name:
        return _logger.getChild(name)
    return _logger


# 便捷函数
def debug(msg: str, **kwargs):
    """记录调试信息"""
    get_logger().debug(msg, **kwargs)


def info(msg: str, **kwargs):
    """记录一般信息"""
    get_logger().info(msg, **kwargs)


def warning(msg: str, **kwargs):
    """记录警告信息"""
    get_logger().warning(msg, **kwargs)


def error(msg: str, **kwargs):
    """记录错误信息"""
    get_logger().error(msg, **kwargs)


def critical(msg: str, **kwargs):
    """记录严重错误"""
    get_logger().critical(msg, **kwargs)
