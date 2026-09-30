#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用真实发票测试处理流程
"""

import os
import sys
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator

def test_real_invoices():
    """测试真实发票处理流程"""
    print("开始真实发票处理测试")
    print("=" * 60)
    
    # 使用您提供的真实发票目录
    input_dir = r"test_invoices"
    if not os.path.exists(input_dir):
        print(f"输入目录 {input_dir} 不存在")
        return
    
    output_dir = "real_invoices_test_output"
    
    # 清理输出目录
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 初始化处理模块
    pdf_processor = PDFInvoiceProcessor()
    file_handler = FileHandler(output_dir)
    excel_generator = ExcelGenerator(output_dir)
    
    # 1. 获取所有PDF文件
    print("1. 扫描PDF文件...")
    pdf_files = pdf_processor.get_all_pdfs(input_dir)
    print(f"   找到 {len(pdf_files)} 个PDF文件")
    
    # 限制测试文件数量，避免处理时间过长
    test_files = pdf_files[:10]  # 只测试前10个文件
    print(f"   限制测试文件数量为: {len(test_files)} 个")
    
    # 显示将要处理的文件
    print("   将要处理的文件:")
    for i, pdf_file in enumerate(test_files):
        size = os.path.getsize(pdf_file)
        print(f"     {i+1}. {os.path.basename(pdf_file)} - {size} 字节")
    
    # 2. 提取发票信息
    print("\n2. 提取发票信息...")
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
    
    # 3. 分类发票
    print("\n3. 分类发票...")
    classified_files = file_handler.classify_invoices(test_files, invoice_infos)
    print(f"   分类完成，共 {len(classified_files)} 个项目:")
    for project_name, files in classified_files.items():
        print(f"     项目: {project_name} ({len(files)} 个文件)")
    
    # 4. 移动文件到项目目录并重命名
    print("\n4. 移动和重命名文件...")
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
            print(f"         购方: {info.buyer_name}, 金额: {info.amount}, 类型: {info.invoice_type}")
    
    # 5. 生成Excel清单
    print("\n5. 生成Excel清单...")
    detail_list_path = excel_generator.generate_invoice_list(moved_files)
    summary_list_path = excel_generator.generate_summary_list(moved_files)
    
    if detail_list_path:
        print(f"   详细清单已生成: {detail_list_path}")
    if summary_list_path:
        print(f"   汇总清单已生成: {summary_list_path}")
    
    # 6. 创建ZIP包
    print("\n6. 创建ZIP压缩包...")
    zip_files = file_handler.create_zip_packages(moved_files)
    for zip_file in zip_files:
        size = os.path.getsize(zip_file) if os.path.exists(zip_file) else 0
        print(f"   ZIP包已创建: {zip_file} - {size} 字节")
    
    print("\n" + "=" * 60)
    print("真实发票处理测试完成！")
    print(f"处理了 {len(test_files)} 个PDF文件")
    print(f"创建了 {len(classified_files)} 个项目分类")
    print(f"生成了 {len(zip_files)} 个ZIP包")
    
    # 验证文件大小保持不变
    print("\n文件大小验证:")
    for project_name, files in moved_files.items():
        print(f"  项目: {project_name}")
        for file_info in files:
            original_path = file_info['file_path'].replace(output_dir, input_dir)  # 原始文件路径
            new_path = file_info['file_path']  # 新文件路径
            
            if os.path.exists(original_path) and os.path.exists(new_path):
                original_size = os.path.getsize(original_path)
                new_size = os.path.getsize(new_path)
                print(f"    {os.path.basename(new_path)}: {original_size} -> {new_size} 字节 ({'✓' if original_size == new_size else '✗'})")

def main():
    """主函数"""
    test_real_invoices()

if __name__ == "__main__":
    main()