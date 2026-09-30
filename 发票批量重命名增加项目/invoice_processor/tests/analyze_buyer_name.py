#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析真实发票中的购方名称
"""

import os
import sys
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def analyze_buyer_name():
    """分析真实发票中的购方名称"""
    print("分析真实发票中的购方名称...")
    
    # 设置测试目录
    test_dir = "test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 获取前3个PDF文件进行分析
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    print(f"将分析 {len(pdf_files)} 个真实PDF文件...")
    
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"\n{'='*60}")
        print(f"分析文件 {i}/{len(pdf_files)}: {pdf_file}")
        print('='*60)
        
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取文本内容
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # 显示文本内容的关键部分
            print("发票文本内容:")
            print("-" * 40)
            # 只显示前800个字符，避免输出过长
            print(text[:800])
            print("-" * 40)
            
            # 分析购方信息
            print("\n购方信息分析:")
            
            # 查找可能的购方名称模式
            patterns = [
                r'([^\s]{2,5})\s*销.*?名称[：:]\s*([^\n\r]*?公司)',
                r'([^\s]{2,5})\s*[\u4e00-\u9fa5]*?\s*名称[：:]\s*([^\n\r]*?公司)',
                r'([^\s]{2,10})\s+销',
                r'购[^\n\r]*?([^\s]{2,10})\s+方',
                r'买[^\n\r]*?([^\s]{2,10})\s+方'
            ]
            
            for j, pattern in enumerate(patterns, 1):
                matches = re.findall(pattern, text, re.DOTALL)
                if matches:
                    print(f"  模式{j}: '{pattern}'")
                    for match in matches:
                        if isinstance(match, tuple):
                            print(f"    购方: {match[0]}, 销方: {match[1]}")
                        else:
                            print(f"    匹配: {match}")
                else:
                    print(f"  模式{j}: '{pattern}' - 无匹配")
            
            # 特别分析"甲某 销 名称：示例商业管理有限公司 买 售 方 方"这种格式
            special_pattern = r'([^\s]{2,10})\s*销.*?名称[：:]\s*([^\n\r]*?公司).*?买'
            special_match = re.search(special_pattern, text, re.DOTALL)
            if special_match:
                buyer = special_match.group(1)
                seller = special_match.group(2)
                print(f"\n  特殊格式分析:")
                print(f"    购方: {buyer}")
                print(f"    销方: {seller}")
            
        except Exception as e:
            print(f"分析PDF文件时出错: {e}")


def main():
    """主函数"""
    print("真实发票购方名称分析工具")
    print("=" * 50)
    
    analyze_buyer_name()


if __name__ == "__main__":
    main()