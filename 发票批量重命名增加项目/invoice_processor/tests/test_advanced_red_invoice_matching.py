#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级冲红发票匹配测试脚本
测试更复杂的冲红发票与被冲红发票之间的关联关系
"""

import os
import sys

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler


def create_complex_test_invoices():
    """创建复杂的测试用发票数据"""
    invoices = []
    
    # 场景1: 标准的冲红发票对（同一购方，金额相等，正负对应）
    normal_invoice1 = InvoiceInfo()
    normal_invoice1.invoice_number = "NOR2023001"
    normal_invoice1.buyer_name = "测试公司A"
    normal_invoice1.amount = "1000.00"
    normal_invoice1.invoice_type = "普票"
    normal_invoice1.invoice_date = "2023年08月10日"
    normal_invoice1.is_red_invoice = False
    invoices.append(("normal1.pdf", normal_invoice1))
    
    red_invoice1 = InvoiceInfo()
    red_invoice1.invoice_number = "RED2023001"
    red_invoice1.buyer_name = "测试公司A"
    red_invoice1.amount = "-1000.00"
    red_invoice1.invoice_type = "普票"
    red_invoice1.invoice_date = "2023年08月15日"
    red_invoice1.is_red_invoice = True
    invoices.append(("red1.pdf", red_invoice1))
    
    # 场景2: 同一购方有多张发票，只冲红其中一张
    normal_invoice2a = InvoiceInfo()
    normal_invoice2a.invoice_number = "NOR2023002"
    normal_invoice2a.buyer_name = "测试公司B"
    normal_invoice2a.amount = "2000.00"
    normal_invoice2a.invoice_type = "专票"
    normal_invoice2a.invoice_date = "2023年08月12日"
    normal_invoice2a.is_red_invoice = False
    invoices.append(("normal2a.pdf", normal_invoice2a))
    
    normal_invoice2b = InvoiceInfo()
    normal_invoice2b.invoice_number = "NOR2023003"
    normal_invoice2b.buyer_name = "测试公司B"
    normal_invoice2b.amount = "3000.00"
    normal_invoice2b.invoice_type = "专票"
    normal_invoice2b.invoice_date = "2023年08月13日"
    normal_invoice2b.is_red_invoice = False
    invoices.append(("normal2b.pdf", normal_invoice2b))
    
    # 只冲红其中一张
    red_invoice2 = InvoiceInfo()
    red_invoice2.invoice_number = "RED2023002"
    red_invoice2.buyer_name = "测试公司B"
    red_invoice2.amount = "-2000.00"
    red_invoice2.invoice_type = "专票"
    red_invoice2.invoice_date = "2023年08月20日"
    red_invoice2.is_red_invoice = True
    invoices.append(("red2.pdf", red_invoice2))
    
    # 场景3: 冲红发票没有对应正数发票
    red_invoice3 = InvoiceInfo()
    red_invoice3.invoice_number = "RED2023003"
    red_invoice3.buyer_name = "测试公司C"
    red_invoice3.amount = "-1500.00"
    red_invoice3.invoice_type = "普票"
    red_invoice3.invoice_date = "2023年08月25日"
    red_invoice3.is_red_invoice = True
    invoices.append(("red3.pdf", red_invoice3))
    
    # 场景4: 正数发票没有被冲红
    normal_invoice4 = InvoiceInfo()
    normal_invoice4.invoice_number = "NOR2023004"
    normal_invoice4.buyer_name = "测试公司D"
    normal_invoice4.amount = "2500.00"
    normal_invoice4.invoice_type = "普票"
    normal_invoice4.invoice_date = "2023年08月28日"
    normal_invoice4.is_red_invoice = False
    invoices.append(("normal4.pdf", normal_invoice4))
    
    return invoices


def test_advanced_red_invoice_matching():
    """测试高级冲红发票匹配逻辑"""
    print("测试高级冲红发票关联性匹配...")
    
    # 创建测试数据
    test_data = create_complex_test_invoices()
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
    # 场景1: 测试公司A的一对发票应该匹配
    # 场景2: 测试公司B的2000.00发票应该匹配，3000.00发票应该剩余
    # 场景3: 测试公司C的冲红发票应该未匹配
    # 场景4: 测试公司D的正数发票应该剩余
    
    expected_matched_count = 2  # 测试公司A和B各一对
    expected_remaining_normal_count = 2  # 测试公司B的3000.00发票和测试公司D的2500.00发票
    expected_remaining_red_count = 1  # 测试公司C的冲红发票
    
    actual_matched_count = len(positive_invoices_matched)
    actual_remaining_normal_count = len(positive_invoices_remaining)
    actual_remaining_red_count = len(red_invoices) - len(positive_invoices_matched)
    
    print(f"\n验证结果:")
    print(f"  匹配成功的发票对: 期望 {expected_matched_count}, 实际 {actual_matched_count}")
    print(f"  剩余的正数发票: 期望 {expected_remaining_normal_count}, 实际 {actual_remaining_normal_count}")
    print(f"  未匹配的冲红发票: 期望 {expected_remaining_red_count}, 实际 {actual_remaining_red_count}")
    
    if (actual_matched_count == expected_matched_count and
        actual_remaining_normal_count == expected_remaining_normal_count and
        actual_remaining_red_count == expected_remaining_red_count):
        print("\n✓ 高级冲红发票关联性匹配测试通过")
        return True
    else:
        print("\n✗ 高级冲红发票关联性匹配测试失败")
        return False


def main():
    """主函数"""
    print("高级冲红发票关联性测试")
    print("=" * 40)
    
    # 测试高级冲红发票匹配
    success = test_advanced_red_invoice_matching()
    
    if success:
        print("\n所有测试通过！")
    else:
        print("\n测试失败，请检查匹配逻辑。")


if __name__ == "__main__":
    main()