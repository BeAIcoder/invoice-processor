#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试示例北路发票的分类功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor

def test_changyuan_classification():
    """测试示例北路发票的分类"""
    print("测试示例北路发票的分类功能...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 查找包含"示例北路"的PDF文件
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")]
    
    changyuan_files = []
    for pdf_file in pdf_files[:10]:  # 只检查前10个文件
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取PDF文本
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # 检查是否包含"示例北路"
            if "示例北路" in text:
                changyuan_files.append(pdf_file)
                
        except Exception as e:
            print(f"读取PDF文件时出错: {e}")
    
    if not changyuan_files:
        print("未找到包含'示例北路'的PDF文件")
        return
    
    print(f"找到 {len(changyuan_files)} 个包含'示例北路'的文件:")
    
    for pdf_file in changyuan_files:
        print(f"\n检查文件: {pdf_file}")
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取发票信息
        info = processor.extract_info_from_pdf(pdf_path)
        if info:
            print(f"  发票号码: {info.invoice_number}")
            print(f"  购方名称: {info.buyer_name}")
            print(f"  金额: {info.amount}")
            print(f"  项目名称: {info.remarks}")
            
            # 显示原始文本中的地址信息
            try:
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    text = ""
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                
                # 查找地址信息
                import re
                address_candidates = [
                    r'(云南省昆明市五华区示例北路600号[^\n\r;；]*)',
                    r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?路[^\n\r;；]*)'
                ]
                
                address_text = ""
                for pattern in address_candidates:
                    address_match = re.search(pattern, text)
                    if address_match:
                        address_text = address_match.group(1)
                        print(f"  地址信息: {address_text}")
                        break
                        
            except Exception as e:
                print(f"  读取PDF文本时出错: {e}")


def main():
    """主函数"""
    print("示例北路发票分类测试工具")
    print("=" * 50)
    
    test_changyuan_classification()


if __name__ == "__main__":
    main()