#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
冲红发票关联性测试脚本
测试冲红发票与被冲红发票之间的关联关系
"""

import os
import sys

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler


def create_test_invoices():
    """创建测试用的发票数据"""
    # 创建正数发票
    normal_invoice1 = InvoiceInfo()
    normal_invoice1.invoice_number = "NOR2023001"
    normal_invoice1.buyer_name = "测试公司A"
    normal_invoice1.amount = "1000.00"
    normal_invoice1.invoice_type = "普票"
    normal_invoice1.invoice_date = "2023年08月10日"
    normal_invoice1.is_red_invoice = False
    
    # 创建对应的冲红发票
    red_invoice1 = InvoiceInfo()
    red_invoice1.invoice_number = "RED2023001"
    red_invoice1.buyer_name = "测试公司A"
    red_invoice1.amount = "-1000.00"
    red_invoice1.invoice_type = "普票"
    red_invoice1.invoice_date = "2023年08月15日"
    red_invoice1.is_red_invoice = True
    
    # 创建另一个正数发票
    normal_invoice2 = InvoiceInfo()
    normal_invoice2.invoice_number = "NOR2023002"
    normal_invoice2.buyer_name = "测试公司B"
    normal_invoice2.amount = "2000.00"
    normal_invoice2.invoice_type = "专票"
    normal_invoice2.invoice_date = "2023年08月12日"
    normal_invoice2.is_red_invoice = False
    
    # 创建不相关的冲红发票
    red_invoice2 = InvoiceInfo()
    red_invoice2.invoice_number = "RED2023002"
    red_invoice2.buyer_name = "测试公司C"
    red_invoice2.amount = "-1500.00"
    red_invoice2.invoice_type = "普票"
    red_invoice2.invoice_date = "2023年08月20日"
    red_invoice2.is_red_invoice = True
    
    return [
        ("normal1.pdf", normal_invoice1),
        ("red1.pdf", red_invoice1),
        ("normal2.pdf", normal_invoice2),
        ("red2.pdf", red_invoice2)
    ]


def test_red_invoice_matching():
    """测试冲红发票匹配逻辑"""
    print("测试冲红发票关联性匹配...")
    
    # 创建测试数据
    test_data = create_test_invoices()
    pdf_files = [item[0] for item in test_data]
    invoice_infos = [item[1] for item in test_data]
    
    # 显示测试数据
    print("\n测试发票数据:")
    for pdf_file, info in test_data:
        print(f"  文件: {pdf_file}")
        print(f"    发票号码: {info.invoice_number}")
        print(f"    购方名称: {info.buyer_name}")
        print(f"    金额: {info.amount}")
        print(f"    是否冲红: {info.is_red_invoice}")
        print()
    
    # 测试文件处理模块的冲红发票处理功能
    file_handler = FileHandler(".")
    red_invoices, positive_invoices_matched, positive_invoices_remaining = file_handler.handle_red_invoices(pdf_files, invoice_infos)
    
    print(f"识别结果:")
    print(f"  冲红发票数量: {len(red_invoices)}")
    print(f"  匹配到被冲红发票数量: {len(positive_invoices_matched)}")
    print(f"  未匹配的正数发票数量: {len(positive_invoices_remaining)}")
    
    # 显示匹配结果
    if positive_invoices_matched:
        print("\n匹配成功的发票对:")
        for i, item in enumerate(positive_invoices_matched):
            info = item['invoice_info']
            print(f"  被冲红发票 {i+1}:")
            print(f"    发票号码: {info.invoice_number}")
            print(f"    购方名称: {info.buyer_name}")
            print(f"    金额: {info.amount}")
    
    if positive_invoices_remaining:
        print("\n未匹配的正数发票:")
        for i, item in enumerate(positive_invoices_remaining):
            info = item['invoice_info']
            print(f"  正数发票 {i+1}:")
            print(f"    发票号码: {info.invoice_number}")
            print(f"    购方名称: {info.buyer_name}")
            print(f"    金额: {info.amount}")
    
    # 验证匹配逻辑是否正确
    # 应该匹配到: 测试公司A的1000.00正数发票和对应的-1000.00冲红发票
    # 应该剩余: 测试公司B的2000.00正数发票（无对应冲红）
    # 应该剩余: 测试公司C的-1500.00冲红发票（无对应正数发票）
    
    expected_matched_count = 1  # 测试公司A的一对发票
    expected_remaining_normal_count = 1  # 测试公司B的正数发票
    expected_remaining_red_count = 1  # 测试公司C的冲红发票
    
    if (len(positive_invoices_matched) == expected_matched_count and
        len(positive_invoices_remaining) == expected_remaining_normal_count and
        len(red_invoices) == expected_remaining_red_count + expected_matched_count):
        print("\n✓ 冲红发票关联性匹配测试通过")
        return True
    else:
        print("\n✗ 冲红发票关联性匹配测试失败")
        print(f"  期望匹配数量: {expected_matched_count}, 实际: {len(positive_invoices_matched)}")
        print(f"  期望剩余正数发票数量: {expected_remaining_normal_count}, 实际: {len(positive_invoices_remaining)}")
        print(f"  期望冲红发票数量: {expected_remaining_red_count + expected_matched_count}, 实际: {len(red_invoices)}")
        return False


def main():
    """主函数"""
    print("冲红发票关联性测试")
    print("=" * 30)
    
    # 测试冲红发票匹配
    success = test_red_invoice_matching()
    
    if success:
        print("\n所有测试通过！")
    else:
        print("\n测试失败，请检查匹配逻辑。")


if __name__ == "__main__":
    main()