#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试第一个文件的项目名称提取问题
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def debug_first_file():
    """调试第一个文件的项目名称提取问题"""
    print("调试第一个文件的项目名称提取问题...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 获取第一个PDF文件
    pdf_file = "未知公司_1206.72_普票_239890.pdf"
    pdf_path = os.path.join(test_dir, pdf_file)
    
    print(f"调试文件: {pdf_file}")
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 提取发票信息
    info = processor.extract_info_from_pdf(pdf_path)
    
    if info:
        print(f"发票号码: {info.invoice_number}")
        print(f"购方名称: {info.buyer_name}")
        print(f"金额: {info.amount}")
        print(f"发票类型: {info.invoice_type}")
        print(f"项目名称: {info.remarks}")
        
        # 显示原始文本内容
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            print("\nPDF完整文本内容:")
            print("-" * 40)
            print(text)
            print("-" * 40)
            
            # 分析项目名称来源
            print("\n详细分析:")
            import re
            
            # 查找地址信息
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
                
                # 检查项目名称是否来自地址关键词
                if info.remarks in address_text:
                    print(f"项目名称 '{info.remarks}' 在地址中找到")
                else:
                    # 检查是否是地址中的关键词
                    keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区', '花街', '示例北路']
                    found_keyword = False
                    for keyword in keywords:
                        if keyword in address_text and keyword == info.remarks:
                            print(f"项目名称 '{info.remarks}' 是地址关键词")
                            found_keyword = True
                            break
                    
                    if not found_keyword:
                        # 检查是否是地址中的最后一个词
                        chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                        print(f"地址中的中文词语: {chinese_words}")
                        if chinese_words:
                            last_word = chinese_words[-1]
                            print(f"地址中最后一个词: {last_word}")
                            if last_word == info.remarks:
                                print(f"项目名称 '{info.remarks}' 是地址最后一个词")
                            else:
                                print(f"项目名称 '{info.remarks}' 不是地址最后一个词")
                        else:
                            print("地址中未找到中文词语")
            else:
                print("未找到地址信息")
                
                # 检查是否来自品牌信息
                brand_pattern = r'品牌[：:]\s*([^\s;]+)'
                brand_match = re.search(brand_pattern, text)
                if brand_match:
                    brand_name = brand_match.group(1)
                    print(f"找到品牌信息: {brand_name}")
                    if brand_name == info.remarks:
                        print(f"项目名称 '{info.remarks}' 来自品牌信息")
                    else:
                        print(f"项目名称 '{info.remarks}' 不是品牌信息")
                else:
                    print("未找到品牌信息")
                    
                # 检查是否来自备注信息
                remarks_patterns = [
                    r'备[^\n\r]*注[^\n\r]*(.*)',
                    r'备注[：:]\s*([^\n\r]+)',
                    r'备[^\n\r]*注[^\n\r]*\n\s*([^\n\r]+)'
                ]
                
                remarks_text = ""
                for pattern in remarks_patterns:
                    remarks_match = re.search(pattern, text)
                    if remarks_match:
                        remarks_text = remarks_match.group(1).strip()
                        print(f"找到备注信息: {remarks_text}")
                        break
                
                if remarks_text and remarks_text == info.remarks:
                    print(f"项目名称 '{info.remarks}' 来自备注信息")
                elif remarks_text:
                    print(f"项目名称 '{info.remarks}' 不是备注信息")
                else:
                    print("未找到备注信息")
        except Exception as e:
            print(f"读取PDF文本时出错: {e}")
    else:
        print("未能提取发票信息")


def main():
    """主函数"""
    print("第一个文件项目名称提取问题调试工具")
    print("=" * 50)
    
    debug_first_file()


if __name__ == "__main__":
    main()