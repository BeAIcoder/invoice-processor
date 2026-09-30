#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import sys

from openpyxl.utils import get_column_letter


def get_app_dir() -> str:
    """获取应用程序根目录，兼容 PyInstaller 冻结模式。

    - 开发模式：返回 src/ 的上级目录（即项目根目录）
    - PyInstaller onefile 模式：返回 exe 文件所在目录（sys.executable 的目录），
      而非 _MEIPASS 临时解压目录——这样 exe 旁边的 config.yaml 才能被用户修改生效。
    - PyInstaller onedir 模式：返回 exe 文件所在目录。
    """
    if getattr(sys, 'frozen', False):
        # 冻结模式：exe 同目录（用户可放置 config.yaml）
        return os.path.dirname(sys.executable)
    # 开发模式：项目根目录 = src/ 的上级
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ensure_unique_filepath(path: str) -> str:
    directory = os.path.dirname(path)
    name, ext = os.path.splitext(path)
    if not os.path.exists(path):
        return path
    counter = 1
    while True:
        new_path = f"{name}_{counter}{ext}"
        if not os.path.exists(new_path):
            return new_path
        counter += 1


def auto_fit_column_width(worksheet) -> None:
    for column in worksheet.columns:
        max_length = 0
        column_index = column[0].column if column[0].column else 1
        column_letter = get_column_letter(int(column_index))
        for cell in column:
            try:
                if cell.value and len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except (ValueError, TypeError, AttributeError):
                pass
        adjusted_width = min(max_length + 2, 50)
        worksheet.column_dimensions[column_letter].width = adjusted_width


def parse_date_to_year_month(date_str: str) -> str:
    if not date_str:
        return ""
    patterns = [
        r'(\d{4})年(\d{1,2})月\d{1,2}日',
        r'(\d{4})-(\d{1,2})-\d{1,2}',
        r'(\d{4})\.(\d{1,2})\.\d{1,2}',
        r'(\d{4})/(\d{1,2})/\d{1,2}',
    ]
    for pattern in patterns:
        match = re.search(pattern, date_str)
        if match:
            year = match.group(1)
            month = match.group(2)
            short_year = year[-2:] if len(year) == 4 else year
            return f"{short_year}年{int(month)}月"
    return ""


def sanitize_filename(filename: str) -> str:
    illegal_chars = r'[<>:"/\\|?*\x00-\x1F]'
    filename = re.sub(illegal_chars, '', filename)
    filename = filename.strip()
    if not filename:
        return "未命名"
    return filename


def validate_zip_path(file_path: str, base_dir: str) -> bool:
    abs_base = os.path.abspath(base_dir)
    abs_file = os.path.abspath(file_path)
    if not abs_file.startswith(abs_base + os.sep) and abs_file != abs_base:
        return False
    norm_path = os.path.normpath(file_path)
    if '..' in norm_path.split(os.sep):
        return False
    return True


def parse_amount(amount_str: str) -> float:
    """将发票金额字符串解析为 float，失败时返回 0.0。

    统一处理以下场景：
    - None 或空字符串
    - 含千分位逗号（如 "1,234.56"）
    - 含 ¥/￥ 货币符号
    - 含前导/尾随空格
    - 冲红发票负数金额（如 "-1000.00"）
    - 正则捕获的负号后含空格（如 "- 1000.00"，由 -?\\s* 模式产生）
    """
    if not amount_str:
        return 0.0
    try:
        # 移除逗号、货币符号、空格（负号后的空格也要清除）
        cleaned = str(amount_str).replace(',', '').replace('¥', '').replace('￥', '')
        cleaned = cleaned.replace(' ', '').strip()
        if not cleaned:
            return 0.0
        return float(cleaned)
    except (ValueError, TypeError):
        return 0.0


# Excel 金额列统一数字格式（千分位 + 两位小数）
AMOUNT_NUMBER_FORMAT = '#,##0.00'


def apply_amount_format(cell) -> None:
    """给 openpyxl 单元格设置金额数字格式（千分位 + 两位小数）。"""
    cell.number_format = AMOUNT_NUMBER_FORMAT
