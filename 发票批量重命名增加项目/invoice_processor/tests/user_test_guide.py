#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户测试指南 - 发票处理系统
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def user_test_guide():
    """用户测试指南"""
    print("发票处理系统用户测试指南")
    print("=" * 40)
    
    print("\n1. 准备工作:")
    print("   - 确保已安装所有依赖包:")
    print("     pip install -r requirements.txt")
    print("   - 准备需要处理的发票PDF文件")
    
    print("\n2. 测试购买方名称提取功能:")
    print("   本系统已优化购买方名称提取逻辑，支持以下格式:")
    print("   - 标准格式:")
    print("     购方信息：")
    print("     名称：北京创新科技有限公司")
    print("   - 变体格式:")
    print("     购买方信息：")
    print("     名称：广州贸易有限公司")
    
    # 演示文本提取
    sample_text = """
    增值税电子发票
    发票代码：01234567890123456789
    发票号码：12345678
    校验码：98765432109876543210
    
    购方信息：
    名称：北京创新科技有限公司
    纳税人识别号：911101087654321098
    
    价税合计：10600.00
    """
    
    processor = PDFInvoiceProcessor()
    info = processor._parse_invoice_info(sample_text)
    
    print(f"\n3. 演示提取结果:")
    print(f"   发票号码: {info.invoice_number}")
    print(f"   购方名称: {info.buyer_name}")
    print(f"   金额: {info.amount}")
    print(f"   发票类型: {info.invoice_type}")
    
    print("\n4. 完整处理流程测试:")
    print("   - 创建测试输出目录")
    output_dir = "user_test_output"
    os.makedirs(output_dir, exist_ok=True)
    print(f"   - 输出目录: {output_dir}")
    
    print("\n5. 验证结果:")
    print("   - 检查输出目录中的文件是否按购买方名称正确分类")
    print("   - 检查文件名是否包含购买方名称")
    print("   - 检查生成的Excel清单和ZIP包")
    
    print("\n6. 常见问题及解决方案:")
    print("   问题1: 购买方名称显示为'未知公司'")
    print("     解决方案: 检查PDF文件是否为可编辑文本格式，扫描版需要OCR处理")
    
    print("   问题2: 发票信息提取不准确")
    print("     解决方案: 根据实际发票格式调整pdf_processor.py中的正则表达式")
    
    print("   问题3: 程序运行后提示完成但没有输出文件")
    print("     解决方案: 检查导出目录权限和磁盘空间")
    
    print("\n" + "="*50)
    print("🎉 测试指南完成！")
    print("如需进行实际测试，请运行主程序: python main.py")


def main():
    """主函数"""
    user_test_guide()


if __name__ == "__main__":
    main()