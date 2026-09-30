#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查发票文本内容
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def inspect_invoice_text():
    """检查发票文本内容"""
    print("检查发票文本内容...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 获取前3个PDF文件进行测试
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    print(f"将检查 {len(pdf_files)} 个PDF文件...")
    
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"\n{'='*60}")
        print(f"检查文件 {i}/{len(pdf_files)}: {pdf_file}")
        print('='*60)
        
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取发票文本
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
            
            # 查找特定关键词
            import re
            address_pattern = r'不动产地址[：:](.*?)[;；]'
            address_match = re.search(address_pattern, text)
            if address_match:
                address_text = address_match.group(1)
                print(f"\n不动产地址: {address_text}")
                
                # 提取地址中的中文词语
                chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                print(f"地址中的中文词语: {chinese_words}")
                
                # 检查是否包含特定关键词
                keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
                found_keywords = []
                for keyword in keywords:
                    if keyword in address_text:
                        found_keywords.append(keyword)
                
                if found_keywords:
                    print(f"找到的关键词: {found_keywords}")
                else:
                    print("未找到预定义关键词")
            else:
                print("\n未找到不动产地址信息")
                
        except Exception as e:
            print(f"读取PDF文本时出错: {e}")


def main():
    """主函数"""
    print("发票文本内容检查工具")
    print("=" * 50)
    
    inspect_invoice_text()


if __name__ == "__main__":
    main()