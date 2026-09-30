#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冲红发票配对与重复发票去重测试。

覆盖：
- 冲红发票与原票自动配对（同购方 + 金额绝对值相等 + 一对一）
- 未匹配的冲红发票（找不到原票）
- 不同购方名称不配对
- 重复发票去重（发票号码+校验码幂等）
- 未知发票号码不参与去重
"""

from src.config_manager import ConfigManager
from src.file_handler import FileHandler
from src.models import InvoiceInfo


def _make_info(buyer, amount, direction="正数发票", number="12345678", check_code="12345678901234567890"):
    return InvoiceInfo(
        invoice_number=number,
        check_code=check_code,
        buyer_name=buyer,
        amount=amount,
        invoice_direction=direction,
        extraction_success=True,
    )


# ---------- 冲红发票配对 ----------

def test_red_invoice_matched_with_positive():
    """冲红发票应与同购方、同金额绝对值的正数发票配对。"""
    infos = [
        _make_info("测试公司", "1000.00", "正数发票", number="111"),
        _make_info("测试公司", "-1000.00", "冲红发票", number="222"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 1
    red_idx, pos_idx = result["matched"][0]
    assert red_idx == 1  # 冲红发票索引
    assert pos_idx == 0  # 正数发票索引
    assert len(result["unmatched_red"]) == 0


def test_red_invoice_unmatched_when_no_positive():
    """找不到对应原票的冲红发票应出现在 unmatched_red 中。"""
    infos = [
        _make_info("测试公司", "-500.00", "冲红发票", number="222"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 0
    assert len(result["unmatched_red"]) == 1
    assert result["unmatched_red"][0] == 0


def test_red_invoice_not_matched_different_buyer():
    """不同购方名称的发票不应配对。"""
    infos = [
        _make_info("公司A", "1000.00", "正数发票", number="111"),
        _make_info("公司B", "-1000.00", "冲红发票", number="222"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 0
    assert len(result["unmatched_red"]) == 1


def test_red_invoice_one_to_one_matching():
    """一对一匹配：一张冲红只配一张原票，不重复匹配。"""
    infos = [
        _make_info("测试公司", "1000.00", "正数发票", number="111"),
        _make_info("测试公司", "-1000.00", "冲红发票", number="222"),
        _make_info("测试公司", "-1000.00", "冲红发票", number="333"),
    ]
    result = FileHandler.match_red_invoices(infos)

    # 只有一张正数发票，只能匹配一张冲红
    assert len(result["matched"]) == 1
    assert len(result["unmatched_red"]) == 1


def test_red_invoice_amount_with_comma():
    """金额含千分位逗号时也应正确配对。"""
    infos = [
        _make_info("测试公司", "1,000.00", "正数发票", number="111"),
        _make_info("测试公司", "-1,000.00", "冲红发票", number="222"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 1
    assert len(result["unmatched_red"]) == 0


def test_red_invoice_multiple_pairs():
    """多对冲红配对：两个不同购方各自配对成功。"""
    infos = [
        _make_info("公司A", "1000.00", "正数发票", number="111"),
        _make_info("公司A", "-1000.00", "冲红发票", number="222"),
        _make_info("公司B", "2000.00", "正数发票", number="333"),
        _make_info("公司B", "-2000.00", "冲红发票", number="444"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 2
    assert len(result["unmatched_red"]) == 0


def test_red_invoice_none_infos_skipped():
    """None 的发票信息应被跳过，不影响配对。"""
    infos = [
        None,
        _make_info("测试公司", "1000.00", "正数发票", number="111"),
        None,
        _make_info("测试公司", "-1000.00", "冲红发票", number="222"),
    ]
    result = FileHandler.match_red_invoices(infos)

    assert len(result["matched"]) == 1
    assert len(result["unmatched_red"]) == 0


# ---------- 重复发票去重 ----------

def test_deduplicate_identical_invoices():
    """发票号码+校验码完全相同的发票应被标记为重复。"""
    infos = [
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),  # 完全重复
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 1
    assert duplicates[0] == 1  # 第二个是重复


def test_deduplicate_different_check_code_not_duplicate():
    """发票号码相同但校验码不同的发票不应被标记为重复。"""
    infos = [
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),
        _make_info("公司A", "1000.00", number="111", check_code="BBB"),
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 0


def test_deduplicate_different_number_not_duplicate():
    """发票号码不同的发票不应被标记为重复。"""
    infos = [
        _make_info("公司A", "1000.00", number="111"),
        _make_info("公司A", "1000.00", number="222"),
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 0


def test_deduplicate_unknown_number_skipped():
    """发票号码为"未知"的发票不参与去重。"""
    infos = [
        _make_info("公司A", "1000.00", number="未知", check_code=""),
        _make_info("公司A", "1000.00", number="未知", check_code=""),
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 0


def test_deduplicate_none_skipped():
    """None 的发票信息不参与去重。"""
    infos = [
        None,
        _make_info("公司A", "1000.00", number="111"),
        None,
        _make_info("公司A", "1000.00", number="111"),  # 与第二个重复
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 1
    assert duplicates[0] == 3


def test_deduplicate_no_check_code():
    """校验码为空时仅用发票号码做去重。"""
    infos = [
        _make_info("公司A", "1000.00", number="111", check_code=""),
        _make_info("公司A", "1000.00", number="111", check_code=""),  # 号码相同，校验码为空
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 1


def test_deduplicate_three_duplicates():
    """三张完全相同的发票应标记后两张为重复。"""
    infos = [
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),
        _make_info("公司A", "1000.00", number="111", check_code="AAA"),
    ]
    duplicates = FileHandler.deduplicate_invoices(infos)

    assert len(duplicates) == 2
    assert duplicates == [1, 2]
