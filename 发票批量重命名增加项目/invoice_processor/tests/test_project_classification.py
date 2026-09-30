#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试按项目名称分类发票功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler


def test_project_classification():
    """测试按项目名称分类发票功能"""
    print("测试按项目名称分类发票功能...")
    
    # 设置测试目录
    test_dir = "test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 初始化处理器
    processor = PDFInvoiceProcessor()
    file_handler = FileHandler("project_test_output")
    
    # 获取前3个PDF文件进行测试
    pdf_files = [os.path.join(test_dir, f) for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
    print(f"找到 {len(pdf_files)} 个PDF文件")
    
    # 提取发票信息
    invoice_infos = []
    for pdf_file in pdf_files:
        print(f"处理: {os.path.basename(pdf_file)}")
        info = processor.extract_info_from_pdf(pdf_file)
        if info:
            print(f"  购方名称: {info.buyer_name}")
            print(f"  项目名称: {info.remarks}")
            print(f"  金额: {info.amount}")
            invoice_infos.append(info)
    
    # 分类发票
    classified = file_handler.classify_invoices(pdf_files, invoice_infos)
    print(f"\n分类结果:")
    for project, files in classified.items():
        print(f"  项目: {project} ({len(files)} 个文件)")
        for file_info in files:
            print(f"    文件: {os.path.basename(file_info['file_path'])}")
    
    print(f"\n分类完成，共 {len(classified)} 个项目")
    
    # 验证分类结果
    success = True
    for project, files in classified.items():
        if project == "未知项目":
            print(f"警告: 存在未分类的项目")
            success = False
    
    if success:
        print("✓ 项目分类功能正常")
    else:
        print("✗ 项目分类存在问题")
    
    return success


def main():
    """主函数"""
    print("按项目名称分类发票功能测试")
    print("=" * 40)
    
    success = test_project_classification()
    
    if success:
        print("\n" + "=" * 40)
        print("✓ 测试通过！项目分类功能正常。")
        print("=" * 40)
    else:
        print("\n" + "=" * 40)
        print("✗ 测试失败！项目分类存在问题。")
        print("=" * 40)


if __name__ == "__main__":
    main()