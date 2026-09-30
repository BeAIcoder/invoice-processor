#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试项目名称提取功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_project_extraction():
    """测试项目名称提取"""
    print("测试项目名称提取功能...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 获取前3个PDF文件进行测试
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    print(f"将测试 {len(pdf_files)} 个PDF文件...")
    
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"\n{'='*60}")
        print(f"测试文件 {i}/{len(pdf_files)}: {pdf_file}")
        print('='*60)
        
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取发票信息
        info = processor.extract_info_from_pdf(pdf_path)
        
        if info:
            print(f"发票号码: {info.invoice_number}")
            print(f"购方名称: {info.buyer_name}")
            print(f"金额: {info.amount}")
            print(f"发票类型: {info.invoice_type}")
            print(f"备注信息: {info.remarks}")
            
            # 显示原始文本内容的一部分，帮助分析
            try:
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    text = ""
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                
                print("\nPDF文本内容预览:")
                print("-" * 40)
                # 显示包含"备注"、"铺位"、"品牌"、"项目"等关键词的内容
                lines = text.split('\n')
                for line in lines:
                    if any(keyword in line for keyword in ['备注', '铺位', '品牌', '项目']):
                        print(line.strip())
                print("-" * 40)
            except Exception as e:
                print(f"读取PDF文本时出错: {e}")
        else:
            print("未能提取发票信息")


def main():
    """主函数"""
    print("项目名称提取测试工具")
    print("=" * 50)
    
    test_project_extraction()


if __name__ == "__main__":
    main()