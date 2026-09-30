#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试真实发票文件处理
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_real_invoices_processing():
    """测试真实发票文件处理"""
    print("测试真实发票文件处理...")
    
    # 设置测试目录
    test_dir = "test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    
    # 获取前3个PDF文件进行测试
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
    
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
            
            # 检查购买方名称是否正确提取
            if info.buyer_name != "未知公司" and len(info.buyer_name) > 2:
                print(f"✓ 购方名称提取成功: {info.buyer_name}")
                success_count += 1
            else:
                print(f"✗ 购方名称提取失败: {info.buyer_name}")
        else:
            print("✗ 未能提取发票信息")
    
    print(f"\n{'='*60}")
    print(f"处理总结: {success_count}/{len(pdf_files)} 个文件处理成功")
    if success_count == len(pdf_files):
        print("🎉 所有文件处理成功！购买方名称提取功能已正确实现。")
    else:
        print("❌ 部分文件处理失败！需要进一步优化。")
    print('='*60)


def main():
    """主函数"""
    print("真实发票文件处理测试")
    print("=" * 50)
    
    test_real_invoices_processing()


if __name__ == "__main__":
    main()