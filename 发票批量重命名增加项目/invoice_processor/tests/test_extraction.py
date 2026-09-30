#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试发票信息提取功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_extraction_with_sample_text():
    """使用示例文本测试提取功能"""
    processor = PDFInvoiceProcessor()
    
    # 模拟发票文本内容
    sample_text = """
    增值税电子普通发票
    发票代码: 12345678901234567890
    发票号码: 12345678
    校验码: 98765432109876543210
    
    购方信息
    名称: 北京科技有限公司
    纳税人识别号: 912345678901234567
    地址、电话: 北京市朝阳区xxx
    开户行及账号: 中国银行北京分行 1234567890123456789
    
    销方信息
    名称: 上海电子有限公司
    纳税人识别号: 987654321098765432
    地址、电话: 上海市浦东新区xxx
    开户行及账号: 工商银行上海分行 9876543210987654321
    
    商品或服务名称 金额
    软件服务费 1000.00
    价税合计: 1060.00
    """
    
    # 提取信息
    info = processor._parse_invoice_info(sample_text)
    
    print("提取结果:")
    print(f"发票号码: {info.invoice_number}")
    print(f"校验码: {info.check_code}")
    print(f"购方名称: {info.buyer_name}")
    print(f"金额: {info.amount}")
    print(f"发票类型: {info.invoice_type}")


def test_extraction_with_file():
    """测试实际PDF文件的信息提取"""
    processor = PDFInvoiceProcessor()
    
    # 查找测试发票文件
    test_dir = "test_invoices"
    if os.path.exists(test_dir):
        for filename in os.listdir(test_dir):
            if filename.endswith(".pdf"):
                pdf_path = os.path.join(test_dir, filename)
                print(f"\n处理文件: {pdf_path}")
                
                # 提取信息
                info = processor.extract_info_from_pdf(pdf_path)
                
                if info:
                    print("提取结果:")
                    print(f"发票号码: {info.invoice_number}")
                    print(f"校验码: {info.check_code}")
                    print(f"购方名称: {info.buyer_name}")
                    print(f"金额: {info.amount}")
                    print(f"发票类型: {info.invoice_type}")
                else:
                    print("未能提取信息")


def main():
    """主测试函数"""
    print("测试发票信息提取功能...")
    
    # 测试示例文本
    print("\n=== 测试示例文本 ===")
    test_extraction_with_sample_text()
    
    # 测试实际文件
    print("\n=== 测试实际PDF文件 ===")
    test_extraction_with_file()


if __name__ == "__main__":
    main()