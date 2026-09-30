#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查PDF文件内容
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pdfplumber


def inspect_pdf_content(pdf_path):
    """检查PDF文件内容"""
    print(f"检查文件: {pdf_path}")
    print("-" * 50)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                print(f"\n页面 {i+1}:")
                print("=" * 30)
                
                # 提取文本
                text = page.extract_text()
                if text:
                    print("文本内容:")
                    print(text)
                    print()
                else:
                    print("无文本内容")
                
                # 提取表格
                tables = page.extract_tables()
                if tables:
                    print("表格内容:")
                    for j, table in enumerate(tables):
                        print(f"  表格 {j+1}:")
                        for row in table:
                            print(f"    {row}")
                else:
                    print("无表格内容")
                    
    except Exception as e:
        print(f"检查PDF文件时出错: {e}")


def main():
    """主函数"""
    test_dir = "test_invoices"
    if not os.path.exists(test_dir):
        print(f"测试目录 {test_dir} 不存在")
        return
    
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")]
    if not pdf_files:
        print(f"测试目录 {test_dir} 中没有PDF文件")
        return
    
    # 优先检查新创建的PDF文件
    realistic_pdfs = [f for f in pdf_files if "realistic" in f]
    if realistic_pdfs:
        for pdf_file in realistic_pdfs:
            pdf_path = os.path.join(test_dir, pdf_file)
            inspect_pdf_content(pdf_path)
            print("\n" + "="*60 + "\n")
    else:
        # 如果没有新创建的PDF文件，检查所有PDF文件
        for pdf_file in pdf_files:
            pdf_path = os.path.join(test_dir, pdf_file)
            inspect_pdf_content(pdf_path)
            print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()