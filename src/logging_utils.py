"""
Logging Utilities - 统一的日志配置模块
提供标准化的 logger 创建方法，避免代码重复
"""
import logging


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    创建标准化的 logger

    Args:
        name: logger 名称
        level: 日志级别，默认 logging.INFO

    Returns:
        配置好的 logger 实例
    """
    logger = logging.getLogger(name)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    logger.setLevel(level)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(f"[{name}] [%(levelname)s] %(message)s"))
    logger.addHandler(handler)

    return logger
