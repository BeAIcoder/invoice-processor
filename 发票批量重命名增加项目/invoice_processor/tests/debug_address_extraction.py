#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试地址信息提取
"""

import os
import sys
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def debug_address_extraction():
    """调试地址信息提取"""
    print("调试地址信息提取...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 获取第一个PDF文件
    pdf_file = "未知公司_1206.72_普票_239890.pdf"
    pdf_path = os.path.join(test_dir, pdf_file)
    
    print(f"调试文件: {pdf_file}")
    
    # 提取PDF文本
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        print("PDF完整文本内容:")
        print("-" * 40)
        print(text)
        print("-" * 40)
        
        # 测试地址提取逻辑
        print("\n测试地址提取逻辑:")
        
        # 查找包含地址信息的文本
        address_candidates = [
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?街[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?路[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?大道[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?花街[^\n\r]*)'
        ]
        
        address_text = ""
        for pattern in address_candidates:
            address_match = re.search(pattern, text)
            if address_match:
                address_text = address_match.group(1)
                print(f"匹配到地址模式 '{pattern}': {address_text}")
                break
        
        if address_text:
            print(f"找到地址信息: {address_text}")
            
            # 提取地址中的关键词
            # 尝试匹配常见的地址关键词
            keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
            project_name = "未知项目"
            for keyword in keywords:
                if keyword in address_text:
                    project_name = keyword
                    print(f"匹配到关键词: {keyword}")
                    break
            
            # 如果没有匹配到预定义关键词，则提取地址中的最后一个词作为项目名称
            if project_name == "未知项目":
                # 提取地址中的中文词语
                chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                print(f"地址中的中文词语: {chinese_words}")
                if chinese_words:
                    # 使用最后一个有意义的词作为项目名称
                    project_name = chinese_words[-1]
                    print(f"使用最后一个词作为项目名称: {project_name}")
            
            print(f"最终项目名称: {project_name}")
        else:
            print("未找到地址信息")
            
        # 测试当前PDF处理器的提取结果
        print("\n测试当前PDF处理器的提取结果:")
        processor = PDFInvoiceProcessor()
        info = processor.extract_info_from_pdf(pdf_path)
        if info:
            print(f"提取的项目名称: {info.remarks}")
            
    except Exception as e:
        print(f"读取PDF文本时出错: {e}")


def main():
    """主函数"""
    print("地址信息提取调试工具")
    print("=" * 50)
    
    debug_address_extraction()


if __name__ == "__main__":
    main()