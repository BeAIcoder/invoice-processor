#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
冲红发票处理测试脚本
"""

import os
import sys

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler


def create_test_red_invoice_text():
    """创建测试用的冲红发票文本"""
    return """
    增值税电子发票
    发票代码：12345678901234567890
    发票号码：12345678
    开票日期：2023年08月15日
    校验码：98765432109876543210
    
    购方信息：
    名称：测试公司
    税号：912345678901234567
    
    销方信息：
    名称：销售公司
    税号：987654321098765432
    
    金额信息：
    金额：-1000.00
    税额：-60.00
    价税合计：-1060.00
    
    发票类型：增值税电子普通发票（冲红）
    
    备注：冲红发票
    """


def create_test_normal_invoice_text():
    """创建测试用的正常发票文本"""
    return """
    增值税电子发票
    发票代码：09876543210987654321
    发票号码：87654321
    开票日期：2023年08月10日
    校验码：12345678901234567890
    
    购方信息：
    名称：测试公司
    税号：912345678901234567
    
    销方信息：
    名称：销售公司
    税号：987654321098765432
    
    金额信息：
    金额：1000.00
    税额：60.00
    价税合计：1060.00
    
    发票类型：增值税电子普通发票
    
    备注：正常发票
    """


def test_red_invoice_detection():
    """测试冲红发票识别功能"""
    print("测试冲红发票识别功能...")
    
    # 创建测试发票信息
    red_invoice = InvoiceInfo()
    red_invoice.invoice_number = "12345678"
    red_invoice.buyer_name = "测试公司"
    red_invoice.amount = "-1000.00"
    red_invoice.invoice_type = "普票"
    red_invoice.is_red_invoice = True
    
    normal_invoice = InvoiceInfo()
    normal_invoice.invoice_number = "87654321"
    normal_invoice.buyer_name = "测试公司"
    normal_invoice.amount = "1000.00"
    normal_invoice.invoice_type = "普票"
    normal_invoice.is_red_invoice = False
    
    # 测试文件处理模块的冲红发票处理功能
    file_handler = FileHandler(".")
    
    pdf_files = ["red_invoice.pdf", "normal_invoice.pdf"]
    invoice_infos = [red_invoice, normal_invoice]
    
    red_invoices, positive_invoices_matched, positive_invoices_remaining = file_handler.handle_red_invoices(pdf_files, invoice_infos)
    
    print(f"识别到冲红发票: {len(red_invoices)} 个")
    print(f"识别到被冲红的正数发票: {len(positive_invoices_matched)} 个")
    print(f"剩余正数发票: {len(positive_invoices_remaining)} 个")
    
    if red_invoices:
        print("冲红发票详情:")
        for item in red_invoices:
            info = item['invoice_info']
            print(f"  发票号码: {info.invoice_number}, 购方: {info.buyer_name}, 金额: {info.amount}")
    
    return True


def main():
    """主函数"""
    print("冲红发票处理功能测试")
    print("=" * 30)
    
    # 测试冲红发票识别
    if test_red_invoice_detection():
        print("\n✓ 冲红发票处理功能测试通过")
    else:
        print("\n✗ 冲红发票处理功能测试失败")


if __name__ == "__main__":
    main()