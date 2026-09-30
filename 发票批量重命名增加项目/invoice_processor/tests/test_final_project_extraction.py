#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试最终的项目名称提取逻辑
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_final_project_extraction():
    """测试最终的项目名称提取逻辑"""
    print("测试最终的项目名称提取逻辑...")
    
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
    
    address_keyword_count = 0
    brand_name_count = 0
    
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
                
                # 分析项目名称来源
                print("\n项目名称来源分析:")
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
                        break
                
                if address_text:
                    print(f"找到地址信息: {address_text}")
                    
                    # 检查项目名称是否来自地址关键词
                    if info.remarks in address_text:
                        print(f"-> 项目名称来自地址信息: {info.remarks}")
                        address_keyword_count += 1
                    else:
                        # 检查是否是地址中的关键词
                        keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区', '花街']
                        found_keyword = False
                        for keyword in keywords:
                            if keyword in address_text and keyword == info.remarks:
                                print(f"-> 项目名称来自地址关键词: {info.remarks}")
                                address_keyword_count += 1
                                found_keyword = True
                                break
                        
                        if not found_keyword:
                            # 检查是否是地址中的最后一个词
                            chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                            if chinese_words and chinese_words[-1] == info.remarks:
                                print(f"-> 项目名称来自地址最后一个词: {info.remarks}")
                                address_keyword_count += 1
                            else:
                                print(f"-> 项目名称未来自地址信息")
                elif "品牌" in text:
                    # 检查是否来自品牌信息
                    brand_pattern = r'品牌[：:]\s*([^\s;]+)'
                    brand_match = re.search(brand_pattern, text)
                    if brand_match and brand_match.group(1) == info.remarks:
                        print(f"-> 项目名称来自品牌信息: {info.remarks}")
                        brand_name_count += 1
                        print("注意：该文件没有地址信息，使用了品牌名称")
                else:
                    print("-> 未找到地址或品牌信息")
            except Exception as e:
                print(f"读取PDF文本时出错: {e}")
        else:
            print("未能提取发票信息")
    
    print(f"\n统计结果:")
    print(f"使用地址关键词作为项目名称的文件数: {address_keyword_count}")
    print(f"使用品牌名称作为项目名称的文件数: {brand_name_count}")
    print(f"总计测试文件数: {len(pdf_files)}")


def main():
    """主函数"""
    print("最终项目名称提取逻辑测试工具")
    print("=" * 50)
    
    test_final_project_extraction()


if __name__ == "__main__":
    main()