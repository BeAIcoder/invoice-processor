#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试按项目名称处理发票功能
包括：提取信息、重命名、按项目分类、生成清单、打包ZIP
"""

import os
import sys
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def test_complete_project_processing():
    """测试完整的项目处理流程"""
    print("测试完整的项目处理流程...")
    
    # 设置测试目录
    test_input_dir = r"test_invoices"
    test_output_dir = r"test_output"
    
    # 清理输出目录
    if os.path.exists(test_output_dir):
        shutil.rmtree(test_output_dir)
    os.makedirs(test_output_dir, exist_ok=True)
    
    print(f"输入目录: {test_input_dir}")
    print(f"输出目录: {test_output_dir}")
    
    # 检查输入目录是否存在
    if not os.path.exists(test_input_dir):
        print(f"错误: 输入目录 {test_input_dir} 不存在")
        return
    
    # 初始化处理器
    pdf_processor = PDFInvoiceProcessor()
    file_handler = FileHandler(test_output_dir)
    excel_generator = ExcelGenerator(test_output_dir)
    
    # 1. 获取所有PDF文件（只测试前5个文件以节省时间）
    print("正在扫描PDF文件...")
    pdf_files = pdf_processor.get_all_pdfs(test_input_dir)
    pdf_files = pdf_files[:5]  # 只处理前5个文件
    
    print(f"找到 {len(pdf_files)} 个PDF文件")
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    # 2. 提取发票信息
    print("正在提取发票信息...")
    invoice_infos = []
    for i, pdf_file in enumerate(pdf_files):
        print(f"处理文件 {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
        info = pdf_processor.extract_info_from_pdf(pdf_file)
        if info:
            print(f"  发票号码: {info.invoice_number}, 购方名称: {info.buyer_name}, 金额: {info.amount}, 项目: {info.remarks}")
            invoice_infos.append(info)
        else:
            print(f"  未能提取发票信息")
            # 创建默认信息
            from pdf_processor import InvoiceInfo
            info = InvoiceInfo()
            info.invoice_number = "未知"
            info.buyer_name = "未知公司"
            info.amount = "0.00"
            info.invoice_type = "未知"
            info.remarks = "未知项目"
            invoice_infos.append(info)
    
    # 3. 分类发票
    print("正在分类发票...")
    classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
    print(f"分类完成，共 {len(classified_files)} 个项目")
    
    # 显示分类结果
    for project_name, files in classified_files.items():
        print(f"  项目: {project_name} ({len(files)} 个文件)")
        for file_info in files:
            print(f"    - {os.path.basename(file_info['file_path'])}")
    
    # 4. 移动文件到项目目录并重命名
    print("正在移动和重命名文件...")
    moved_files = file_handler.move_files_to_project_dirs(classified_files)
    
    # 显示移动后的文件
    print("移动和重命名完成:")
    for project_name, files in moved_files.items():
        print(f"  项目: {project_name}")
        for file_info in files:
            print(f"    - {os.path.basename(file_info['file_path'])}")
    
    # 5. 生成Excel清单
    print("正在生成Excel清单...")
    detail_list_path = excel_generator.generate_invoice_list(moved_files)
    summary_list_path = excel_generator.generate_summary_list(moved_files)
    
    if detail_list_path:
        print(f"详细清单已生成: {detail_list_path}")
    if summary_list_path:
        print(f"汇总清单已生成: {summary_list_path}")
    
    # 6. 创建ZIP包
    print("正在创建ZIP压缩包...")
    zip_files = file_handler.create_zip_packages(moved_files)
    for zip_file in zip_files:
        print(f"ZIP包已创建: {zip_file}")
    
    print("\n所有处理完成！")
    print(f"处理结果保存在: {test_output_dir}")


def main():
    """主函数"""
    print("完整项目处理测试工具")
    print("=" * 50)
    
    test_complete_project_processing()


if __name__ == "__main__":
    main()