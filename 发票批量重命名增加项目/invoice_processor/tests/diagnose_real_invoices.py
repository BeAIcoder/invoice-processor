#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断真实发票文件的购买方名称提取问题
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def diagnose_real_invoices():
    """诊断真实发票文件"""
    print("诊断真实发票文件的购买方名称提取问题...")
    
    # 设置测试目录
    test_dir = "test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 获取前5个PDF文件进行测试
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")][:5]
    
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
            print(f"校验码: {info.check_code}")
            print(f"购方名称: {info.buyer_name}")
            print(f"金额: {info.amount}")
            print(f"发票类型: {info.invoice_type}")
            
            # 如果购方名称是"未知公司"，尝试深入分析
            if info.buyer_name == "未知公司":
                print("\n深入分析:")
                # 重新提取文本并手动检查
                try:
                    import pdfplumber
                    with pdfplumber.open(pdf_path) as pdf:
                        text = ""
                        for page in pdf.pages:
                            page_text = page.extract_text()
                            if page_text:
                                text += page_text + "\n"
                        
                        # 显示部分文本内容
                        print("PDF文本内容预览(前500字符):")
                        print("-" * 40)
                        print(text[:500])
                        print("-" * 40)
                        
                        # 尝试手动提取购买方名称
                        import re
                        buyer_patterns = [
                            r'购方信息.*?名称[：:]\s*([^\n\r]+)',
                            r'购买方信息.*?名称[：:]\s*([^\n\r]+)',
                            r'购方[：:]\s*([^\n\r]+)',
                            r'购方名称[：:]\s*([^\n\r]+)',
                            r'名称[：:]\s*([^\n\r]+)',
                            r'([^:\n\r]{5,30}公司[^\n\r]*)'
                        ]
                        
                        found = False
                        for pattern in buyer_patterns:
                            match = re.search(pattern, text, re.DOTALL)
                            if match:
                                result = match.group(1).strip()
                                print(f"模式 '{pattern}' 匹配结果: {result}")
                                found = True
                        
                        if not found:
                            print("未找到匹配的购买方名称模式")
                            
                except Exception as e:
                    print(f"分析PDF文件时出错: {e}")
        else:
            print("未能提取发票信息")


def main():
    """主函数"""
    print("真实发票购买方名称提取问题诊断工具")
    print("=" * 50)
    
    diagnose_real_invoices()


if __name__ == "__main__":
    main()