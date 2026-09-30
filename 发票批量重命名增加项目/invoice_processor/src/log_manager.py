#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional

from .utils import get_app_dir


class LogManager:
    _initialized = False

    @classmethod
    def setup_logger(cls, config=None) -> None:
        if cls._initialized:
            return

        log_level_str = 'INFO'
        log_dir = 'logs'
        max_bytes = 10485760
        backup_count = 5
        log_format = '%(asctime)s [%(levelname)s] [%(name)s] %(message)s'

        if config:
            log_level_str = config.get('logging.level', 'INFO')
            log_dir = config.get('logging.log_dir', 'logs')
            max_bytes = config.get('logging.max_bytes', 10485760)
            backup_count = config.get('logging.backup_count', 5)
            log_format = config.get('logging.format', log_format)

        log_level = getattr(logging, log_level_str.upper(), logging.INFO)

        root_logger = logging.getLogger()
        root_logger.setLevel(log_level)

        formatter = logging.Formatter(log_format)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

        try:
            # 相对路径锚定到应用程序目录（兼容 PyInstaller 冻结模式）
            if not os.path.isabs(log_dir):
                log_dir = os.path.join(get_app_dir(), log_dir)
            os.makedirs(log_dir, exist_ok=True)
            log_file = os.path.join(log_dir, 'invoice_processor.log')
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8',
            )
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        except (IOError, OSError) as e:
            root_logger.warning(f"无法创建日志文件，仅使用控制台输出: {e}")

        cls._initialized = True

    @classmethod
    def get_logger(cls, module_name: str) -> logging.Logger:
        return logging.getLogger(module_name)
