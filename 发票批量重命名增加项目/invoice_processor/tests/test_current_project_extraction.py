#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试当前项目名称提取逻辑
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_current_project_extraction():
    """测试当前项目名称提取逻辑"""
    print("测试当前项目名称提取逻辑...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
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
                # 显示包含"不动产地址"、"品牌"等关键词的内容
                lines = text.split('\n')
                for line in lines:
                    if any(keyword in line for keyword in ['不动产地址', '品牌', '铺位']):
                        print(line.strip())
                print("-" * 40)
                
                # 分析项目名称来源
                print("\n项目名称来源分析:")
                if "品牌" in text and info.remarks in text:
                    # 检查是否来自品牌信息
                    brand_pattern = r'品牌[：:]\s*([^\s;]+)'
                    import re
                    brand_match = re.search(brand_pattern, text)
                    if brand_match and brand_match.group(1) == info.remarks:
                        print(f"项目名称来自品牌信息: {info.remarks}")
                        continue
                
                if "不动产地址" in text:
                    # 检查是否来自不动产地址
                    address_pattern = r'不动产地址[：:](.*?)[;；]'
                    address_match = re.search(address_pattern, text)
                    if address_match:
                        address_text = address_match.group(1)
                        print(f"不动产地址: {address_text}")
                        
                        # 检查是否应该从地址中提取关键词
                        if "茶溪" in address_text and "茶溪" in info.remarks:
                            print(f"项目名称来自地址关键词: {info.remarks}")
                        else:
                            # 提取地址中的关键词
                            keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
                            found_keywords = []
                            for keyword in keywords:
                                if keyword in address_text:
                                    found_keywords.append(keyword)
                            
                            if found_keywords:
                                print(f"地址中包含关键词: {', '.join(found_keywords)}")
                                print(f"但项目名称是: {info.remarks}")
                                print("-> 项目名称未来自地址关键词")
                            else:
                                # 提取地址中的中文词语
                                chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                                if chinese_words:
                                    print(f"地址中的中文词语: {', '.join(chinese_words)}")
                                    print(f"但项目名称是: {info.remarks}")
                                    print("-> 项目名称未来自地址关键词")
            except Exception as e:
                print(f"读取PDF文本时出错: {e}")
        else:
            print("未能提取发票信息")


def main():
    """主函数"""
    print("当前项目名称提取逻辑测试工具")
    print("=" * 50)
    
    test_current_project_extraction()


if __name__ == "__main__":
    main()