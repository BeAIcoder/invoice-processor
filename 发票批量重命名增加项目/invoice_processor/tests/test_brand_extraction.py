#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试品牌信息提取功能
"""

import os
import sys
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor

def test_brand_extraction():
    """测试品牌信息提取"""
    print("测试品牌信息提取功能")
    print("=" * 50)
    
    # 使用您提供的真实发票目录
    input_dir = r"test_invoices"
    if not os.path.exists(input_dir):
        print(f"输入目录 {input_dir} 不存在")
        return
    
    # 获取前几个PDF文件进行测试
    pdf_files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.pdf')]
    test_files = pdf_files[:5]  # 只测试前5个文件
    
    processor = PDFInvoiceProcessor()
    
    for i, pdf_file in enumerate(test_files):
        print(f"\n测试文件 {i+1}: {os.path.basename(pdf_file)}")
        
        # 提取PDF文本
        try:
            import pdfplumber
            with pdfplumber.open(pdf_file) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            print("发票文本中的品牌相关信息:")
            
            # 查找品牌信息
            brand_patterns = [
                r'品牌[：:]\s*([^\s;；]+)',
                r'品牌[:：]\s*([^;；\n\r]+)',
                r'品牌\s*[:：]?\s*([^\s;；]+)'
            ]
            
            brand_name = None
            for pattern in brand_patterns:
                brand_match = re.search(pattern, text)
                if brand_match:
                    brand_name = brand_match.group(1).strip()
                    print(f"  匹配模式: {pattern}")
                    print(f"  提取的品牌: {brand_name}")
                    break
            
            if not brand_name:
                print("  未找到品牌信息")
            
            # 查找铺位信息
            stall_patterns = [
                r'铺位[：:]\s*([^\s;；]+)',
                r'铺位[:：]\s*([^;；\n\r]+)'
            ]
            
            stall_info = None
            for pattern in stall_patterns:
                stall_match = re.search(pattern, text)
                if stall_match:
                    stall_info = stall_match.group(1).strip()
                    print(f"  铺位信息: {stall_info}")
                    break
            
            if not stall_info:
                print("  未找到铺位信息")
            
            # 查找地址信息
            address_patterns = [
                r'不动产地址[：:](.*?)[;；]',
                r'(云南省昆明市西山区西山风景名胜区茶溪[^\n\r;；]*)',
                r'(云南省昆明市五华区示例北路600号[^\n\r;；]*)'
            ]
            
            address_text = None
            for pattern in address_patterns:
                address_match = re.search(pattern, text)
                if address_match:
                    address_text = address_match.group(1).strip()
                    print(f"  地址信息: {address_text}")
                    break
            
            if not address_text:
                print("  未找到地址信息")
                
            # 使用PDF处理器提取信息
            info = processor.extract_info_from_pdf(pdf_file)
            if info:
                print(f"  项目名称: {info.remarks}")
                print(f"  购方名称: {info.buyer_name}")
                print(f"  发票金额: {info.amount}")
                
        except Exception as e:
            print(f"  处理文件时出错: {e}")

def main():
    """主函数"""
    test_brand_extraction()

if __name__ == "__main__":
    main()