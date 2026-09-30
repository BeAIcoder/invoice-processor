#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修改后的项目名称提取逻辑
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_updated_project_extraction():
    """测试修改后的项目名称提取逻辑"""
    print("测试修改后的项目名称提取逻辑...")
    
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
                if "不动产地址" in text:
                    # 检查是否来自不动产地址
                    address_pattern = r'不动产地址[：:](.*?)[;；]'
                    import re
                    address_match = re.search(address_pattern, text)
                    if address_match:
                        address_text = address_match.group(1)
                        print(f"不动产地址: {address_text}")
                        
                        # 检查项目名称是否来自地址关键词
                        if info.remarks in address_text or info.remarks == "茶溪":
                            print(f"-> 项目名称来自地址关键词: {info.remarks}")
                            address_keyword_count += 1
                        else:
                            # 检查地址中是否包含特定关键词
                            keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
                            found_keyword = False
                            for keyword in keywords:
                                if keyword in address_text and keyword == info.remarks:
                                    print(f"-> 项目名称来自地址关键词: {info.remarks}")
                                    address_keyword_count += 1
                                    found_keyword = True
                                    break
                            
                            if not found_keyword:
                                print(f"-> 项目名称未来自地址关键词")
                elif "品牌" in text:
                    # 检查是否来自品牌信息
                    brand_pattern = r'品牌[：:]\s*([^\s;]+)'
                    import re
                    brand_match = re.search(brand_pattern, text)
                    if brand_match and brand_match.group(1) == info.remarks:
                        print(f"-> 项目名称来自品牌信息: {info.remarks}")
                        brand_name_count += 1
            except Exception as e:
                print(f"读取PDF文本时出错: {e}")
        else:
            print("未能提取发票信息")
    
    print(f"\n统计结果:")
    print(f"使用地址关键词作为项目名称的文件数: {address_keyword_count}")
    print(f"使用品牌名称作为项目名称的文件数: {brand_name_count}")


def main():
    """主函数"""
    print("修改后的项目名称提取逻辑测试工具")
    print("=" * 50)
    
    test_updated_project_extraction()


if __name__ == "__main__":
    main()