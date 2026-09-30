#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专门测试购买方名称提取功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_buyer_name_extraction():
    """测试购买方名称提取"""
    processor = PDFInvoiceProcessor()
    
    # 测试用例1: 标准格式（模拟真实发票格式）
    sample_text1 = """
    增值税电子普通发票
    发票代码：12345678901234567890
    发票号码：12345678
    开票日期：2023年01月01日
    校验码：98765432109876543210
    
    购方信息：
    名称：北京科技有限公司
    纳税人识别号：912345678901234567
    地址、电话：北京市朝阳区xxx
    开户行及账号：中国银行北京分行 1234567890123456789
    
    销方信息：
    名称：上海电子有限公司
    纳税人识别号：987654321098765432
    地址、电话：上海市浦东新区xxx
    开户行及账号：工商银行上海分行 9876543210987654321
    
    商品或服务名称 金额
    软件服务费 1000.00
    价税合计：1060.00
    """
    
    # 测试用例2: 另一种格式
    sample_text2 = """
    增值税专用发票
    发票代码 09876543210987654321
    发票号码 87654321
    校验码 12345678901234567890
    
    购买方信息：
    名称：广州贸易有限公司
    纳税人识别号：123456789012345678
    地址、电话：广州市天河区xxx
    开户行及账号：建设银行广州分行 1111111111111111111
    
    商品名称 金额
    设备款 5000.00
    价税合计（大写）伍仟叁佰元整
    （小写）￥5300.00
    """
    
    # 测试用例3: 简化格式
    sample_text3 = """
    电子发票
    号码: 11111111
    购方: 深圳创新有限公司
    金额: 2000.00
    """
    
    # 测试用例4: 用户反馈的问题格式
    sample_text4 = """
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
    
    test_cases = [
        ("标准格式", sample_text1),
        ("另一种格式", sample_text2),
        ("简化格式", sample_text3),
        ("用户反馈问题格式", sample_text4)
    ]
    
    for name, text in test_cases:
        print(f"\n=== 测试 {name} ===")
        info = processor._parse_invoice_info(text)
        print(f"发票号码: {info.invoice_number}")
        print(f"校验码: {info.check_code}")
        print(f"购方名称: {info.buyer_name}")
        print(f"金额: {info.amount}")
        print(f"发票类型: {info.invoice_type}")


def main():
    """主测试函数"""
    print("专门测试购买方名称提取功能...")
    
    # 测试购买方名称提取
    test_buyer_name_extraction()


if __name__ == "__main__":
    main()