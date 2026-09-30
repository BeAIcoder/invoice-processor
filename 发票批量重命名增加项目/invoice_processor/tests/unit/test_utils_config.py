#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工具函数与配置管理回归测试。

覆盖：
- parse_amount 统一金额解析（含负数、千分位、货币符号）
- sanitize_filename 文件名清洗
- parse_date_to_year_month 日期解析
- validate_zip_path ZIP 路径穿越校验
- ConfigManager 配置加载与默认值回退
"""

from src.config_manager import ConfigManager
from src.utils import (
    ensure_unique_filepath,
    parse_amount,
    parse_date_to_year_month,
    sanitize_filename,
    validate_zip_path,
)


# ---------- parse_amount ----------

def test_parse_amount_normal():
    assert parse_amount("1000.00") == 1000.00


def test_parse_amount_negative():
    """冲红发票负金额必须正确解析为负 float。"""
    assert parse_amount("-1000.00") == -1000.00


def test_parse_amount_with_comma():
    assert parse_amount("1,234.56") == 1234.56


def test_parse_amount_with_currency_symbol():
    assert parse_amount("¥1060.00") == 1060.00
    assert parse_amount("￥530.00") == 530.00


def test_parse_amount_none():
    assert parse_amount(None) == 0.0


def test_parse_amount_empty():
    assert parse_amount("") == 0.0


def test_parse_amount_invalid():
    assert parse_amount("abc") == 0.0


def test_parse_amount_negative_with_space():
    """金额模式中 -?\\s* 允许负号后有空格。"""
    assert parse_amount("- 1000.00") == -1000.00


# ---------- sanitize_filename ----------

def test_sanitize_filename_normal():
    assert sanitize_filename("测试文件") == "测试文件"


def test_sanitize_filename_illegal_chars():
    result = sanitize_filename('test<>:"/\\|?*file')
    for c in '<>:"/\\|?*':
        assert c not in result


def test_sanitize_filename_empty():
    assert sanitize_filename("") == "未命名"


# ---------- parse_date_to_year_month ----------

def test_parse_date_chinese():
    assert parse_date_to_year_month("2024年03月20日") == "24年3月"


def test_parse_date_dash():
    assert parse_date_to_year_month("2024-03-20") == "24年3月"


def test_parse_date_dot():
    assert parse_date_to_year_month("2024.03.20") == "24年3月"


def test_parse_date_empty():
    assert parse_date_to_year_month("") == ""


# ---------- validate_zip_path ----------

def test_zip_path_safe():
    assert validate_zip_path("/tmp/output/test.pdf", "/tmp/output") is True


def test_zip_path_traversal():
    assert validate_zip_path("/tmp/output/../secret.pdf", "/tmp/output") is False


# ---------- ConfigManager ----------

def test_config_default_loads():
    """无 config.yaml 文件时应使用内置默认配置正常工作。"""
    config = ConfigManager()
    assert config.get('defaults.unknown_company') == '未知公司'
    assert config.get('defaults.unknown_project') == '未知项目'


def test_config_amount_patterns_support_negative():
    """默认配置的金额正则模式必须包含负号支持。"""
    config = ConfigManager()
    patterns = config.get('extraction.amount_patterns', [])
    assert len(patterns) > 0
    # 每个金额模式都应包含 -? 以支持负数
    for pattern in patterns:
        assert '-?' in pattern or '-\\s' in pattern, \
            f"金额模式应支持负号，实际: {pattern}"


def test_config_tax_amount_patterns_support_negative():
    """税额正则模式也必须包含负号支持。"""
    config = ConfigManager()
    patterns = config.get('extraction.tax_amount_patterns', [])
    assert len(patterns) > 0
    for pattern in patterns:
        assert '-?' in pattern or '-\\s' in pattern, \
            f"税额模式应支持负号，实际: {pattern}"


def test_config_get_nested():
    config = ConfigManager()
    assert config.get('gui.window_title') is not None
    assert config.get('nonexistent.key', 'fallback') == 'fallback'


def test_config_get_section():
    config = ConfigManager()
    defaults = config.get_section('defaults')
    assert isinstance(defaults, dict)
    assert 'unknown_company' in defaults
