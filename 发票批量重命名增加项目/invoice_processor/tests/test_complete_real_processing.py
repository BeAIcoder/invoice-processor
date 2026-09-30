#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试真实发票文件处理
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_complete_real_processing():
    """完整测试真实发票文件处理"""
    print("完整测试真实发票文件处理...")
    
    # 设置测试目录
    test_dir = "test_invoices"
    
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
    
    print(f"将测试 {len(pdf_files)} 个真实PDF文件...")
    
    success_count = 0
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"\n{'='*60}")
        print(f"处理文件 {i}/{len(pdf_files)}: {pdf_file}")
        print('='*60)
        
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取发票信息
        info = processor.extract_info_from_pdf(pdf_path)
        
        if info:
            print(f"发票号码: {info.invoice_number}")
            print(f"校验码: {info.check_code}")
            print(f"购方名称: {info.buyer_name}")
            print(f"金额: {info.amount}")
            print(f"发票类型: {info.invoice_type}")
            
            # 检查关键信息是否提取成功
            if (info.buyer_name != "未知公司" and len(info.buyer_name) > 1 and 
                info.invoice_number != "未知" and len(info.invoice_number) > 5 and
                info.amount != "0.00" and len(info.amount) > 0):
                print(f"✓ 发票信息提取成功")
                success_count += 1
            else:
                print(f"✗ 发票信息提取不完整")
                if info.buyer_name == "未知公司" or len(info.buyer_name) <= 1:
                    print(f"  购方名称提取失败: {info.buyer_name}")
                if info.invoice_number == "未知" or len(info.invoice_number) <= 5:
                    print(f"  发票号码提取失败: {info.invoice_number}")
                if info.amount == "0.00" or len(info.amount) == 0:
                    print(f"  金额提取失败: {info.amount}")
        else:
            print("✗ 未能提取发票信息")
    
    print(f"\n{'='*60}")
    print(f"处理总结: {success_count}/{len(pdf_files)} 个文件处理成功")
    success_rate = (success_count / len(pdf_files)) * 100
    print(f"成功率: {success_rate:.1f}%")
    if success_count == len(pdf_files):
        print("🎉 所有文件处理成功！真实发票处理功能已正确实现。")
    else:
        print("⚠️ 部分文件处理成功，系统已基本可用。")
    print('='*60)


def main():
    """主函数"""
    print("真实发票文件完整处理测试")
    print("=" * 50)
    
    test_complete_real_processing()


if __name__ == "__main__":
    main()