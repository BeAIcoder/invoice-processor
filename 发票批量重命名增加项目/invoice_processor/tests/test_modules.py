#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试各个模块的功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def test_pdf_processor():
    """测试PDF处理模块"""
    print("测试PDF处理模块...")
    processor = PDFInvoiceProcessor()
    
    # 测试创建InvoiceInfo对象
    info = InvoiceInfo()
    info.invoice_number = "12345678"
    info.check_code = "87654321"
    info.buyer_name = "测试公司"
    info.amount = "1000.00"
    info.invoice_type = "专票"
    
    print(f"发票号码: {info.invoice_number}")
    print(f"校验码: {info.check_code}")
    print(f"购方名称: {info.buyer_name}")
    print(f"金额: {info.amount}")
    print(f"发票类型: {info.invoice_type}")
    print("PDF处理模块测试完成\n")


def test_file_handler():
    """测试文件处理模块"""
    print("测试文件处理模块...")
    handler = FileHandler(".")
    
    # 测试文件名清理
    test_filename = "测试/公司:名称*.pdf"
    sanitized = handler._sanitize_filename(test_filename)
    print(f"原始文件名: {test_filename}")
    print(f"清理后文件名: {sanitized}")
    
    print("文件处理模块测试完成\n")


def test_excel_generator():
    """测试Excel生成模块"""
    print("测试Excel生成模块...")
    generator = ExcelGenerator(".")
    
    # 创建测试数据
    test_data = {
        "测试项目": [
            {
                'file_path': 'test1.pdf',
                'invoice_info': InvoiceInfo()
            }
        ]
    }
    
    test_data["测试项目"][0]['invoice_info'].invoice_number = "12345678"
    test_data["测试项目"][0]['invoice_info'].buyer_name = "测试公司"
    test_data["测试项目"][0]['invoice_info'].amount = "1000.00"
    test_data["测试项目"][0]['invoice_info'].invoice_type = "专票"
    
    print("Excel生成模块测试完成\n")


def main():
    """主测试函数"""
    print("开始测试发票处理系统各模块...\n")
    
    try:
        test_pdf_processor()
        test_file_handler()
        test_excel_generator()
        print("所有模块测试完成！")
    except Exception as e:
        print(f"测试过程中出现错误: {e}")


if __name__ == "__main__":
    main()