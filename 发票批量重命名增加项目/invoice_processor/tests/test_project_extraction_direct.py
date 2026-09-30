#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试项目名称提取功能
"""

import os
import sys
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor

def test_project_extraction():
    """测试项目名称提取"""
    print("测试项目名称提取功能...")
    
    # 模拟包含不同地址信息的文本
    test_texts = [
        # 金湾测试文本
        "不动产地址:云南省昆明市西山区金湾;铺位:B001;品牌:金湾品牌店",
        # 示例北路测试文本
        "不动产地址:云南省昆明市五华区示例北路600号;铺位:A3201001;品牌:示例品牌公司",
        # 其他测试文本
        "不动产地址:云南省昆明市盘龙区北京路123号;铺位:C001;品牌:北京路品牌店"
    ]
    
    processor = PDFInvoiceProcessor()
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n测试文本 {i}: {text}")
        
        # 手动测试地址关键词提取逻辑（模拟PDF处理器中的逻辑）
        project_name = extract_project_name_from_text(text)
        print(f"提取的项目名称: {project_name}")

def extract_project_name_from_text(text):
    """从文本中提取项目名称"""
    project_name = "未知项目"
    
    # 优先从整个文本中查找地址信息
    address_text = ""
    
    # 查找包含地址信息的文本
    address_candidates = [
        r'不动产地址[：:](.*?)[;；]',
        r'(云南省昆明市西山区西山风景名胜区茶溪[^\n\r;；]*)',
        r'(云南省昆明市五华区示例北路600号[^\n\r;；]*)',
        r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?街[^\n\r;；]*)',
        r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?路[^\n\r;；]*)',
        r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?大道[^\n\r;；]*)',
        r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?花街[^\n\r;；]*)'
    ]
    
    for pattern in address_candidates:
        address_match = re.search(pattern, text)
        if address_match:
            address_text = address_match.group(1)
            break
    
    if address_text:
        # 提取地址中的关键词
        # 尝试匹配常见的地址关键词
        keywords = ['茶溪', '商业街', '购物中心', '广场', '大厦', '园区', '金湾', '示例北路']
        for keyword in keywords:
            if keyword in address_text:
                project_name = keyword
                return project_name
        # 如果没有匹配到预定义关键词，则提取地址中的最后一个词作为项目名称
        if project_name == "未知项目":
            # 提取地址中的中文词语
            chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
            if chinese_words:
                # 使用最后一个有意义的词作为项目名称
                # 过滤掉一些无意义的词
                meaningful_words = [word for word in chinese_words if len(word) > 1 and word not in ['备', '注', '开票', '下载', '次数']]
                if meaningful_words:
                    # 特别处理品牌信息
                    brand_match = re.search(r'品牌[：:]\s*([^\s;]+)', address_text)
                    if brand_match:
                        project_name = brand_match.group(1)
                    else:
                        project_name = meaningful_words[-1]
                else:
                    # 特别处理品牌信息
                    brand_match = re.search(r'品牌[：:]\s*([^\s;]+)', address_text)
                    if brand_match:
                        project_name = brand_match.group(1)
                    else:
                        project_name = chinese_words[-1]
    else:
        # 如果没有地址信息，再尝试从品牌信息中提取
        brand_pattern = r'品牌[：:]\s*([^\s;]+)'
        brand_match = re.search(brand_pattern, text)
        
        if brand_match:
            project_name = brand_match.group(1)
        else:
            # 如果没有品牌信息，尝试使用铺位信息
            stall_pattern = r'铺位[：:]\s*([^\s;]+)'
            stall_match = re.search(stall_pattern, text)
            
            if stall_match:
                project_name = stall_match.group(1)
    
    return project_name

def main():
    """主函数"""
    print("项目名称提取测试工具")
    print("=" * 50)
    
    test_project_extraction()


if __name__ == "__main__":
    main()