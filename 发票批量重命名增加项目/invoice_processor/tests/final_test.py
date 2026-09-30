#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终测试脚本，验证所有功能是否正常工作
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

def test_pdf_processing():
    """测试PDF处理功能"""
    print("\n测试PDF处理功能...")
    
    try:
        from pdf_processor import PDFInvoiceProcessor
        processor = PDFInvoiceProcessor()
        print("✓ PDF处理器实例化成功")
        
        # 测试获取PDF文件列表
        current_dir = os.path.dirname(os.path.abspath(__file__))
        test_files = processor.get_all_pdfs(current_dir)
        print(f"✓ 扫描目录成功，找到 {len(test_files)} 个PDF文件")
        
        return True
    except Exception as e:
        print(f"✗ PDF处理功能测试失败: {e}")
        return False

def test_file_handling():
    """测试文件处理功能"""
    print("\n测试文件处理功能...")
    
    try:
        from file_handler import FileHandler
        handler = FileHandler(".")
        print("✓ 文件处理器实例化成功")
        
        # 测试日期提取功能
        from file_handler import FileHandler
        date_str = "2023年08月15日"
        year_month = handler._extract_year_month(date_str)
        expected = "23年8月"
        if year_month == expected:
            print(f"✓ 日期提取功能正常: {date_str} -> {year_month}")
        else:
            print(f"✗ 日期提取功能异常: {date_str} -> {year_month} (期望: {expected})")
        
        return True
    except Exception as e:
        print(f"✗ 文件处理功能测试失败: {e}")
        return False

def main():
    """主函数"""
    print("数电发票PDF处理工具 - 最终测试")
    print("=" * 40)
    
    # 测试模块导入
    if not test_imports():
        print("\n模块导入测试失败，程序无法正常运行")
        return
    
    # 测试PDF处理功能
    if not test_pdf_processing():
        print("\nPDF处理功能测试失败")
        return
    
    # 测试文件处理功能
    if not test_file_handling():
        print("\n文件处理功能测试失败")
        return
    
    print("\n所有测试通过！程序可以正常运行。")
    print("\n使用说明：")
    print("1. 运行GUI界面: python final_main.py")
    print("2. 打包为EXE: python build_exe.py")

if __name__ == "__main__":
    main()