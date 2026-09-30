#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试简化后的文件名格式
"""

import os
import sys
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler

def test_simplified_filename():
    """测试简化后的文件名格式"""
    print("测试简化后的文件名格式")
    print("=" * 50)
    
    # 使用您提供的真实发票目录
    input_dir = r"test_invoices"
    if not os.path.exists(input_dir):
        print(f"输入目录 {input_dir} 不存在")
        return
    
    output_dir = "simplified_test_output"
    
    # 清理输出目录
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取前几个PDF文件进行测试
    pdf_files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.pdf')]
    test_files = pdf_files[:5]  # 只测试前5个文件
    
    # 显示将要处理的文件
    print("将要处理的文件:")
    for i, pdf_file in enumerate(test_files):
        size = os.path.getsize(pdf_file)
        print(f"  {i+1}. {os.path.basename(pdf_file)} - {size} 字节")
    
    # 初始化处理模块
    pdf_processor = PDFInvoiceProcessor()
    file_handler = FileHandler(output_dir)
    
    # 1. 提取发票信息
    print("\n1. 提取发票信息...")
    invoice_infos = []
    for i, pdf_file in enumerate(test_files):
        print(f"   处理文件 {i+1}/{len(test_files)}: {os.path.basename(pdf_file)}")
        info = pdf_processor.extract_info_from_pdf(pdf_file)
        if info:
            invoice_infos.append(info)
            print(f"     发票号码: {info.invoice_number}")
            print(f"     购方名称: {info.buyer_name}")
            print(f"     金额: {info.amount}")
            print(f"     项目名称: {info.remarks}")
        else:
            # 创建默认信息
            from pdf_processor import InvoiceInfo
            info = InvoiceInfo()
            info.invoice_number = "未知"
            info.buyer_name = "未知公司"
            info.amount = "0.00"
            info.invoice_type = "未知"
            invoice_infos.append(info)
    
    # 2. 分类发票
    print("\n2. 分类发票...")
    classified_files = file_handler.classify_invoices(test_files, invoice_infos)
    print(f"   分类完成，共 {len(classified_files)} 个项目:")
    for project_name, files in classified_files.items():
        print(f"     项目: {project_name} ({len(files)} 个文件)")
    
    # 3. 移动文件到项目目录并重命名（简化格式）
    print("\n3. 移动和重命名文件（简化格式）...")
    moved_files = file_handler.move_files_to_project_dirs(classified_files)
    
    # 显示移动结果
    print("   处理后的文件:")
    for project_name, files in moved_files.items():
        print(f"     项目: {project_name}")
        for file_info in files:
            file_path = file_info['file_path']
            size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            info = file_info['invoice_info']
            print(f"       {os.path.basename(file_path)} - {size} 字节")
            print(f"         购方: {info.buyer_name}, 品牌: [从文件中提取], 金额: {info.amount}, 类型: {info.invoice_type}")
    
    print("\n" + "=" * 50)
    print("简化文件名格式测试完成！")
    
    # 显示输出目录中的文件
    print("\n输出目录中的文件:")
    for root, dirs, files in os.walk(output_dir):
        level = root.replace(output_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")
    
    # 显示具体的文件名对比
    print("\n文件名对比:")
    print("原始文件名 -> 简化后文件名")
    print("-" * 50)
    for project_name, files in moved_files.items():
        for file_info in files:
            original_name = os.path.basename(file_info['file_path']).replace(output_dir + "\\" + project_name + "\\", "")
            new_name = os.path.basename(file_info['file_path'])
            print(f"{original_name} -> {new_name}")

def main():
    """主函数"""
    test_simplified_filename()

if __name__ == "__main__":
    main()