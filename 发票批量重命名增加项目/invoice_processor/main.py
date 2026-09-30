#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import tkinter as tk

# 开发模式下将项目根目录加入 sys.path；冻结模式下 PyInstaller 已处理
if not getattr(sys, 'frozen', False):
    project_path = os.path.dirname(os.path.abspath(__file__))
    if project_path not in sys.path:
        sys.path.insert(0, project_path)

from src.config_manager import ConfigManager
from src.exceptions import ConfigError
from src.gui_app import InvoiceProcessorApp
from src.log_manager import LogManager
from src.utils import get_app_dir


def main():
    # 使用 get_app_dir() 兼容 PyInstaller 冻结模式
    # 冻结模式下读 exe 同目录的 config.yaml（用户可修改），而非 _MEIPASS 内置副本
    app_dir = get_app_dir()
    config = None
    try:
        config_path = os.path.join(app_dir, 'config.yaml')
        config = ConfigManager(config_path)
    except ConfigError as e:
        print(f"配置加载失败: {e}")
        try:
            config = ConfigManager()
        except Exception:
            print("默认配置加载也失败，退出程序")
            sys.exit(1)
    except Exception as e:
        print(f"配置初始化异常: {e}")
        config = ConfigManager()

    try:
        LogManager.setup_logger(config)
    except Exception as e:
        print(f"日志初始化失败: {e}，继续运行")

    import logging
    logger = LogManager.get_logger('main')
    logger.info("数电发票PDF处理工具启动")

    root = tk.Tk()
    try:
        app = InvoiceProcessorApp(root, config, logger)
        root.mainloop()
    except Exception as e:
        logger.error(f"程序异常退出: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("数电发票PDF处理工具退出")


if __name__ == "__main__":
    main()
