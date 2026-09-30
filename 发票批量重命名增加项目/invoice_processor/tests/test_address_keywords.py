#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试不动产地址关键词提取功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_address_keywords_extraction():
    """测试不动产地址关键词提取"""
    print("测试不动产地址关键词提取功能...")
    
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
            print(f"项目名称: {info.remarks}")
            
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
                # 显示包含"不动产地址"、"茶溪"等关键词的内容
                lines = text.split('\n')
                for line in lines:
                    if any(keyword in line for keyword in ['不动产地址', '茶溪', '商业街', '购物中心', '广场']):
                        print(line.strip())
                print("-" * 40)
                
                # 分析地址中的关键词
                print("\n地址关键词分析:")
                address_pattern = r'不动产地址[：:](.*?)[;；]'
                import re
                address_match = re.search(address_pattern, text)
                if address_match:
                    address_text = address_match.group(1)
                    print(f"提取的地址文本: {address_text}")
                    
                    # 提取地址中的关键词
                    keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
                    found_keywords = []
                    for keyword in keywords:
                        if keyword in address_text:
                            found_keywords.append(keyword)
                    
                    if found_keywords:
                        print(f"发现的关键词: {', '.join(found_keywords)}")
                    else:
                        # 提取地址中的中文词语
                        chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                        if chinese_words:
                            print(f"地址中的中文词语: {', '.join(chinese_words)}")
                            print(f"用作项目名称的词语: {chinese_words[-1]}")
                else:
                    print("未找到不动产地址信息")
            except Exception as e:
                print(f"读取PDF文本时出错: {e}")
        else:
            print("未能提取发票信息")


def main():
    """主函数"""
    print("不动产地址关键词提取测试工具")
    print("=" * 50)
    
    test_address_keywords_extraction()


if __name__ == "__main__":
    main()