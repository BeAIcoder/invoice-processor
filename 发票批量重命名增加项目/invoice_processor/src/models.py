#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class InvoiceInfo:
    invoice_number: Optional[str] = None
    check_code: Optional[str] = None
    buyer_name: Optional[str] = None
    amount: Optional[str] = None
    invoice_type: Optional[str] = None
    remarks: Optional[str] = None
    invoice_date: Optional[str] = None
    project_name: Optional[str] = None
    brand_name: Optional[str] = None
    tax_amount: Optional[str] = None
    tax_rate: Optional[str] = None
    invoice_direction: Optional[str] = None
    # 标记提取是否完整：True=核心字段均成功提取，False=部分字段回退到默认值
    extraction_success: bool = True


@dataclass
class ProcessingResult:
    total_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    classified_projects: int = 0
    zip_packages: List[str] = field(default_factory=list)
    failed_files: List[str] = field(default_factory=list)
    # 扩展统计字段（v3.1 新增）
    incomplete_count: int = 0       # 提取不完整（部分字段回退到默认值）
    duplicate_count: int = 0        # 重复发票被跳过的数量
    red_matched_count: int = 0      # 冲红发票成功配对的对数
    red_unmatched_count: int = 0    # 未找到原票的冲红发票数量
