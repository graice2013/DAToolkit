"""
日志配置模块

本模块负责应用的日志系统配置，包括控制台输出和文件日志轮转。
根据应用的调试模式自动设置日志级别。

使用方式:
    from app.core.logging import logger

    logger.info("应用启动成功")
    logger.error("发生错误", exc_info=True)
"""

import logging
import sys
from logging.handlers import RotatingFileHandler  # 按大小轮转的文件日志处理器
from app.config import settings                   # 导入全局配置


def setup_logging():
    """
    配置并初始化日志系统

    设置根日志记录器，同时配置控制台输出和文件输出两种日志处理器。
    日志文件采用轮转策略，单个文件最大 10MB，最多保留 5 个备份文件。
    同时降低第三方库（uvicorn、sqlalchemy）的日志级别，减少噪音。

    日志格式: "时间 - 日志器名称 - 日志级别 - 日志消息"

    Returns:
        logging.Logger: 配置完成的根日志记录器实例
    """
    # 定义日志输出格式
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    # 根据调试模式决定日志级别：调试模式使用 DEBUG，否则使用 INFO
    log_level = logging.DEBUG if settings.debug else logging.INFO

    # 获取根日志记录器并设置日志级别
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # 创建日志格式化器
    formatter = logging.Formatter(log_format)

    # ==================== 控制台日志处理器 ====================
    console_handler = logging.StreamHandler(sys.stdout)  # 输出到标准输出
    console_handler.setLevel(log_level)                   # 设置控制台日志级别
    console_handler.setFormatter(formatter)               # 设置输出格式
    root_logger.addHandler(console_handler)               # 将控制台处理器添加到根日志器

    # ==================== 文件日志处理器（带轮转） ====================
    file_handler = RotatingFileHandler(
        "app.log",                    # 日志文件路径
        maxBytes=1024 * 1024 * 10,    # 单个日志文件最大 10MB
        backupCount=5,                # 最多保留 5 个备份文件
        encoding="utf-8"              # 使用 UTF-8 编码，支持中文日志
    )
    file_handler.setLevel(log_level)                   # 设置文件日志级别
    file_handler.setFormatter(formatter)               # 设置输出格式
    root_logger.addHandler(file_handler)               # 将文件处理器添加到根日志器

    # ==================== 降低第三方库日志级别 ====================
    # 将 uvicorn 和 sqlalchemy 的日志级别设为 WARNING，避免大量调试信息干扰
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)

    return root_logger


# 模块加载时自动初始化日志系统，创建全局日志器实例
logger = setup_logging()
