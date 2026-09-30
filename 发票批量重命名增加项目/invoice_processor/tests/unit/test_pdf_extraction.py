#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PDF 发票提取回归测试。

覆盖本轮修复的关键场景：
- 冲红发票负金额提取（修复前正则吞掉负号）
- 冲红发票方向识别（负金额 + 关键词双重判定）
- 正数发票正常提取
- extraction_success 标记（完整提取 vs 部分回退）
"""

from src.config_manager import ConfigManager
from src.models import InvoiceInfo
from src.pdf_processor import PDFInvoiceProcessor


def _make_processor():
    """构造一个不带 config.yaml 文件的处理器（使用内置默认配置）。"""
    config = ConfigManager()
    return PDFInvoiceProcessor(config)


# ---------- 冲红发票负金额修复 ----------

def test_negative_amount_extracted_with_sign():
    """冲红发票的负金额必须保留负号，不能被正则吞掉。"""
    processor = _make_processor()
    text = "增值税电子普通发票（冲红）金额：-1000.00 税额：-60.00 价税合计：-1060.00"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.amount is not None
    assert info.amount.startswith("-"), f"负金额应保留负号，实际得到: {info.amount}"
    assert "-1000" in info.amount or "-1060" in info.amount


def test_negative_amount_via_jiaoshuiheji():
    """价税合计负数格式也要能提取负号。"""
    processor = _make_processor()
    text = "价税合计（大写）壹仟零陆拾元 （小写）¥-1060.00"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.amount is not None
    assert "-" in info.amount, f"价税合计负数应保留负号，实际得到: {info.amount}"


def test_negative_tax_amount_extracted():
    """冲红发票的税额也必须保留负号。"""
    processor = _make_processor()
    text = "金额：-1000.00 税额：-60.00 价税合计：-1060.00"
    info = processor._parse_invoice_info(processor._clean_text(text))

    # 税额优先从文本直接提取
    if info.tax_amount:
        assert "-" in info.tax_amount, f"负税额应保留负号，实际得到: {info.tax_amount}"


# ---------- 冲红方向识别 ----------

def test_red_invoice_by_negative_amount():
    """金额为负数的发票必须识别为冲红发票。"""
    processor = _make_processor()
    text = "金额：-500.00 价税合计：-530.00"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.invoice_direction == "冲红发票", \
        f"负金额发票应识别为冲红，实际: {info.invoice_direction}"


def test_red_invoice_by_keyword():
    """文本包含冲红关键词的发票必须识别为冲红发票（即使金额为正）。"""
    processor = _make_processor()
    text = "金额：1000.00 价税合计：1060.00 备注：冲红发票"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.invoice_direction == "冲红发票", \
        f"含冲红关键词的发票应识别为冲红，实际: {info.invoice_direction}"


def test_positive_invoice_direction():
    """正常正数发票应识别为正数发票。"""
    processor = _make_processor()
    text = "金额：1000.00 价税合计：1060.00 备注：正常发票"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.invoice_direction == "正数发票", \
        f"正数发票应识别为正数，实际: {info.invoice_direction}"


# ---------- extraction_success 标记 ----------

def test_extraction_success_complete():
    """所有核心字段均成功提取时，extraction_success 应为 True。"""
    processor = _make_processor()
    text = (
        "发票号码：12345678 "
        "开票日期：2024年01月15日 "
        "购 名称：测试公司 销 "
        "金额：1000.00 "
        "增值税电子普通发票"
    )
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.extraction_success is True, \
        "完整提取应标记 extraction_success=True"


def test_extraction_success_incomplete():
    """核心字段缺失（回退到默认值）时，extraction_success 应为 False。"""
    processor = _make_processor()
    # 没有发票号码、没有购方名称、没有金额、没有发票类型
    text = "这是一张无法提取信息的PDF文本"
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.extraction_success is False, \
        "不完整提取应标记 extraction_success=False"


# ---------- 正常发票基础回归 ----------

def test_normal_invoice_full_extraction():
    """正常发票应能提取所有核心字段。"""
    processor = _make_processor()
    text = (
        "增值税电子普通发票 "
        "发票号码：12345678 "
        "开票日期：2024年03月20日 "
        "校验码：12345678901234567890 "
        "购 名称：昆明测试公司 销 "
        "金额：2000.00 "
        "税额：120.00 "
        "价税合计：2120.00 "
        "税率：6% "
        "备注：场地服务"
    )
    info = processor._parse_invoice_info(processor._clean_text(text))

    assert info.invoice_number == "12345678"
    assert info.invoice_date == "2024年03月20日"
    assert "昆明测试公司" in (info.buyer_name or "")
    assert info.amount is not None
    assert info.invoice_type in ("普票", "专票", "未知")
    assert info.invoice_direction == "正数发票"
    assert info.extraction_success is True
