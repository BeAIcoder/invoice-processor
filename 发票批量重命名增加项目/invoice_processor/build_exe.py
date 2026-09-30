#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本，将程序打包为独立的EXE文件
"""

import os
import sys
import subprocess

def build_exe():
    """使用PyInstaller打包为EXE文件"""
    try:
        # 获取当前目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(current_dir)
        
        # 执行PyInstaller命令
        # --onefile: 打包为单个exe文件
        # --windowed: 不显示控制台窗口
        # --name: 指定生成的exe文件名
        # --icon: 指定图标文件（如果有的话）
        # --add-data: 添加数据文件
        cmd = [
            'pyinstaller',
            '--onefile',
            '--windowed',
            '--name', '发票处理工具',
            '--add-data', 'README.md;.',
            '--add-data', 'config.yaml;.',
            '--hidden-import', 'src',
            '--hidden-import', 'src.models',
            '--hidden-import', 'src.exceptions',
            '--hidden-import', 'src.utils',
            '--hidden-import', 'src.config_manager',
            '--hidden-import', 'src.log_manager',
            '--hidden-import', 'src.pdf_processor',
            '--hidden-import', 'src.file_handler',
            '--hidden-import', 'src.excel_generator',
            '--hidden-import', 'src.gui_app',
            'main.py'
        ]
        
        print("开始打包...")
        print(f"执行命令: {' '.join(cmd)}")
        
        # 执行命令
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("打包成功完成！")
            print("生成的exe文件位于dist目录中")
            print(result.stdout)
        else:
            print("打包失败:")
            print(result.stderr)
            
    except Exception as e:
        print(f"打包过程中出错: {e}")

if __name__ == "__main__":
    build_exe()