#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细调试PDF处理器
"""

import os
import sys
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def detailed_debug():
    """详细调试"""
    print("详细调试PDF处理器...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 获取第一个PDF文件
    pdf_file = "未知公司_1206.72_普票_239890.pdf"
    pdf_path = os.path.join(test_dir, pdf_file)
    
    print(f"测试文件: {pdf_file}")
    
    # 提取PDF文本
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        print("PDF文本内容:")
        print("-" * 40)
        print(text)
        print("-" * 40)
        
        # 手动执行项目名称提取逻辑
        print("\n手动执行项目名称提取逻辑:")
        
        # 备注信息提取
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
                print(f"提取到备注信息: '{remarks_text}'")
                break
        
        # 项目名称提取（从文本中提取）
        project_name = "未知项目"
        
        # 优先从整个文本中查找地址信息
        address_text = ""
        
        # 查找包含地址信息的文本
        address_candidates = [
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?街[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?路[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?大道[^\n\r]*)',
            r'([^\n\r]*?省[^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?花街[^\n\r]*)'
        ]
        
        for pattern in address_candidates:
            address_match = re.search(pattern, text)
            if address_match:
                address_text = address_match.group(1)
                print(f"匹配到地址模式: '{pattern}'")
                print(f"提取到地址信息: '{address_text}'")
                break
        
        if address_text:
            print("从地址信息中提取项目名称:")
            # 提取地址中的关键词
            # 尝试匹配常见的地址关键词
            keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区']
            for keyword in keywords:
                if keyword in address_text:
                    project_name = keyword
                    print(f"匹配到关键词: '{keyword}'")
                    break
            # 如果没有匹配到预定义关键词，则提取地址中的最后一个词作为项目名称
            if project_name == "未知项目":
                # 提取地址中的中文词语
                chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
                print(f"地址中的中文词语: {chinese_words}")
                if chinese_words:
                    # 使用最后一个有意义的词作为项目名称
                    project_name = chinese_words[-1]
                    print(f"使用最后一个词作为项目名称: '{project_name}'")
        else:
            print("没有找到地址信息")
            # 如果没有地址信息，再尝试从品牌信息中提取
            brand_pattern = r'品牌[：:]\s*([^\s;]+)'
            brand_match = re.search(brand_pattern, text)
            
            if brand_match:
                project_name = brand_match.group(1)
                print(f"从品牌信息中提取项目名称: '{project_name}'")
            else:
                print("没有找到品牌信息")
                # 如果没有品牌信息，尝试使用铺位信息
                stall_pattern = r'铺位[：:]\s*([^\s;]+)'
                stall_match = re.search(stall_pattern, text)
                
                if stall_match:
                    project_name = stall_match.group(1)
                    print(f"从铺位信息中提取项目名称: '{project_name}'")
                else:
                    print("没有找到铺位信息")
                    # 如果还是没有，使用备注信息
                    if remarks_text:
                        project_name = remarks_text[:10] if len(remarks_text) > 0 else "未知项目"
                        print(f"使用备注信息作为项目名称: '{project_name}'")
                    else:
                        print("没有备注信息")
                        # 如果没有备注，使用购方名称作为项目名称
                        # 这里需要模拟buyer_name的提取
                        buyer_name = "未知公司"
                        buyer_patterns = [
                            r'购\s+名称[：:]\s*([^\s]{2,10})\s+销',
                            r'购.*?名称[：:]\s*([^\s]{2,10})\s+销',
                            r'购[^\n\r]*?名称[：:]\s*([^\s]{2,10})',
                            r'买[^\n\r]*?名称[：:]\s*([^\s]{2,10})'
                        ]
                        
                        for pattern in buyer_patterns:
                            match = re.search(pattern, text)
                            if match:
                                potential_name = match.group(1).strip()
                                # 清理多余字符
                                potential_name = re.sub(r'\s+', '', potential_name)  # 移除空格
                                potential_name = potential_name.strip(' :：')  # 去除首尾的冒号和空格
                                if potential_name and len(potential_name) > 1 and len(potential_name) < 20:
                                    buyer_name = potential_name
                                    break
                        
                        project_name = buyer_name
                        print(f"使用购方名称作为项目名称: '{project_name}'")
        
        print(f"\n最终项目名称: '{project_name}'")
        
        # 现在测试PDF处理器
        print("\n测试PDF处理器:")
        processor = PDFInvoiceProcessor()
        info = processor.extract_info_from_pdf(pdf_path)
        if info:
            print(f"PDF处理器提取的项目名称: '{info.remarks}'")
            
    except Exception as e:
        print(f"读取PDF文本时出错: {e}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    print("详细调试工具")
    print("=" * 50)
    
    detailed_debug()


if __name__ == "__main__":
    main()