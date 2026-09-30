#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试PDF处理器
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def simple_test():
    """简单测试"""
    print("简单测试PDF处理器...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 获取第一个PDF文件
    pdf_file = "未知公司_1206.72_普票_239890.pdf"
    pdf_path = os.path.join(test_dir, pdf_file)
    
    print(f"测试文件: {pdf_file}")
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 提取发票信息
    info = processor.extract_info_from_pdf(pdf_path)
    
    if info:
        print(f"发票号码: {info.invoice_number}")
        print(f"购方名称: {info.buyer_name}")
        print(f"金额: {info.amount}")
        print(f"发票类型: {info.invoice_type}")
        print(f"备注信息: {info.remarks}")
        print(f"最终项目名称: {info.remarks}")
    else:
        print("未能提取发票信息")


def main():
    """主函数"""
    print("简单测试工具")
    print("=" * 50)
    
    simple_test()


if __name__ == "__main__":
    main()