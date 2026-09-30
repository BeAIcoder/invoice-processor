#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
购买方名称提取问题诊断和解决方案
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def diagnose_buyer_name_extraction(pdf_text):
    """
    诊断购买方名称提取问题
    
    Args:
        pdf_text: PDF文件中的文本内容
    """
    processor = PDFInvoiceProcessor()
    
    print("=== 购买方名称提取问题诊断 ===")
    print("原始文本:")
    print(pdf_text)
    print("\n" + "="*60)
    
    # 使用不同的方法尝试提取购买方名称
    print("尝试不同方法提取购买方名称:")
    
    # 方法1: 标准提取
    info = processor._parse_invoice_info(pdf_text)
    print(f"1. 标准提取结果: {info.buyer_name}")
    
    # 方法2: 手动检查各种可能的模式
    buyer_patterns = [
        r'购方信息.*?名称[：:]\s*([^\n\r]+)',
        r'购买方信息.*?名称[：:]\s*([^\n\r]+)',
        r'购方[：:]\s*([^\n\r]+)',
        r'购方名称[：:]\s*([^\n\r]+)',
        r'名称[：:]\s*([^\n\r]+)',
        r'([^:\n\r]{5,30}公司[^\n\r]*)',
        r'([^\n\r]{2,4}公司[^\n\r]*)',
        r'([^\n\r]*有限公司[^\n\r]*)'
    ]
    
    for i, pattern in enumerate(buyer_patterns, 2):
        import re
        match = re.search(pattern, pdf_text, re.DOTALL)
        if match:
            result = match.group(1).strip()
            print(f"{i}. 模式 '{pattern}' 匹配结果: {result}")
        else:
            print(f"{i}. 模式 '{pattern}' 未匹配到内容")
    
    return info.buyer_name


def main():
    """主函数"""
    print("购买方名称提取问题诊断工具")
    print("=" * 40)
    
    # 示例1: 用户反馈的问题格式
    sample_text1 = """
    增值税电子发票
    发票代码：09876543210987654321
    发票号码：87654321
    开票日期：2023年05月15日
    校验码：12345678901234567890
    
    购方信息：
    名称：广州贸易有限公司
    纳税人识别号：123456789012345678
    地址、电话：广州市天河区xxx
    
    项目 金额
    服务费 3000.00
    价税合计 3180.00
    """
    
    print("诊断示例1 - 用户反馈的问题格式:")
    result1 = diagnose_buyer_name_extraction(sample_text1)
    print(f"最终提取结果: {result1}")
    print("\n" + "="*60 + "\n")
    
    # 示例2: 另一种可能的问题格式
    sample_text2 = """
    发票代码 12345678901234567890
    发票号码 12345678
    校验码 98765432109876543210
    
    购买方信息
    名称：北京科技有限公司
    """
    
    print("诊断示例2 - 另一种可能的问题格式:")
    result2 = diagnose_buyer_name_extraction(sample_text2)
    print(f"最终提取结果: {result2}")
    print("\n" + "="*60 + "\n")
    
    # 解决方案建议
    print("解决方案建议:")
    print("1. 如果购买方名称提取不准确，请检查PDF文件是否为可编辑文本格式")
    print("2. 扫描版PDF可能需要OCR处理后才能正确提取文本")
    print("3. 可以手动修改pdf_processor.py中的正则表达式模式以适应特定发票格式")
    print("4. 如果问题持续存在，请提供发票样本以便进一步优化提取逻辑")


if __name__ == "__main__":
    main()