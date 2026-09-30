#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用真实发票文本测试提取功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_with_real_invoice_text():
    """使用真实发票文本测试提取功能"""
    processor = PDFInvoiceProcessor()
    
    # 模拟真实发票文本
    real_invoice_text = """
增值税电子普通发票
发票代码：01234567890123456789
发票号码：12345678
开票日期：2023年05月20日
校验码：98765432109876543210

购方信息：
名称：北京创新科技有限公司
纳税人识别号：911101087654321098
地址、电话：北京市海淀区中关村大街1号
开户行及账号：中国工商银行北京中关村支行 1234567890123456789

销方信息：
名称：上海信息技术有限公司
纳税人识别号：913800000002567890
地址、电话：上海市浦东新区张江路123号
开户行及账号：中国建设银行上海张江支行 9876543210987654321

商品或服务名称                  金额
软件开发服务                   10000.00

价税合计：10600.00
价税合计（大写）：壹万零陆佰元整

发票类型：增值税电子普通发票
备注：此发票仅供测试使用
"""
    
    print("=== 使用真实发票文本测试 ===")
    print("原始文本:")
    print(real_invoice_text)
    print("\n" + "="*60)
    
    # 提取信息
    info = processor._parse_invoice_info(real_invoice_text)
    
    print("提取结果:")
    print(f"发票号码: {info.invoice_number}")
    print(f"校验码: {info.check_code}")
    print(f"购方名称: {info.buyer_name}")
    print(f"金额: {info.amount}")
    print(f"发票类型: {info.invoice_type}")
    print(f"备注: {info.remarks}")


def main():
    """主函数"""
    print("使用真实发票文本测试提取功能...")
    test_with_real_invoice_text()


if __name__ == "__main__":
    main()