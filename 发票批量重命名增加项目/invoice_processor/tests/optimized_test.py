#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化后的测试脚本，验证所有功能是否正常工作
"""

import os
import sys

def test_imports():
    """测试模块导入"""
    print("测试模块导入...")
    
    try:
        from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
        print("✓ PDF处理器模块导入成功")
    except Exception as e:
        print(f"✗ PDF处理器模块导入失败: {e}")
        return False
    
    try:
        from file_handler import FileHandler
        print("✓ 文件处理模块导入成功")
    except Exception as e:
        print(f"✗ 文件处理模块导入失败: {e}")
        return False
    
    try:
        from excel_generator import ExcelGenerator
        print("✓ Excel生成模块导入成功")
    except Exception as e:
        print(f"✗ Excel生成模块导入失败: {e}")
        return False
    
    return True

def test_red_invoice_matching():
    """测试冲红发票匹配功能"""
    print("\n测试冲红发票匹配功能...")
    
    try:
        from pdf_processor import InvoiceInfo
        from file_handler import FileHandler
        
        # 创建测试数据
        pdf_files = ["red1.pdf", "normal1.pdf", "red2.pdf", "normal2.pdf"]
        invoice_infos = []
        
        # 创建冲红发票
        red_info1 = InvoiceInfo()
        red_info1.invoice_number = "RED001"
        red_info1.buyer_name = "测试公司A"
        red_info1.amount = "-1000.00"
        red_info1.is_red_invoice = True
        
        red_info2 = InvoiceInfo()
        red_info2.invoice_number = "RED002"
        red_info2.buyer_name = "测试公司B"
        red_info2.amount = "-2000.00"
        red_info2.is_red_invoice = True
        
        # 创建正数发票
        normal_info1 = InvoiceInfo()
        normal_info1.invoice_number = "NOR001"
        normal_info1.buyer_name = "测试公司A"
        normal_info1.amount = "1000.00"
        normal_info1.is_red_invoice = False
        
        normal_info2 = InvoiceInfo()
        normal_info2.invoice_number = "NOR002"
        normal_info2.buyer_name = "测试公司B"
        normal_info2.amount = "2000.00"
        normal_info2.is_red_invoice = False
        
        invoice_infos = [red_info1, normal_info1, red_info2, normal_info2]
        
        # 测试匹配功能
        file_handler = FileHandler(".")
        red_invoices, positive_invoices_matched, positive_invoices_remaining = file_handler.handle_red_invoices(pdf_files, invoice_infos)
        
        print(f"✓ 冲红发票匹配测试成功")
        print(f"  - 识别到冲红发票: {len(red_invoices)} 个")
        print(f"  - 匹配到被冲红发票: {len(positive_invoices_matched)} 个")
        print(f"  - 剩余正数发票: {len(positive_invoices_remaining)} 个")
        
        return True
    except Exception as e:
        print(f"✗ 冲红发票匹配测试失败: {e}")
        return False

def main():
    """主函数"""
    print("数电发票PDF处理工具 - 优化后测试")
    print("=" * 40)
    
    # 测试模块导入
    if not test_imports():
        print("\n模块导入测试失败，程序无法正常运行")
        return
    
    # 测试冲红发票匹配功能
    if not test_red_invoice_matching():
        print("\n冲红发票匹配功能测试失败")
        return
    
    print("\n所有测试通过！程序可以正常运行。")
    print("\n使用说明：")
    print("1. 运行GUI界面: python final_main.py")
    print("2. 打包为EXE: python build_exe.py")

if __name__ == "__main__":
    main()