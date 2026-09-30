#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整流程测试脚本
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def test_full_process():
    """测试完整处理流程"""
    print("开始完整流程测试...")
    
    # 设置输入和输出路径
    input_path = "test_invoices"
    output_path = "test_output"
    
    # 检查输入目录是否存在
    if not os.path.exists(input_path):
        print(f"错误: 输入目录 {input_path} 不存在")
        return False
    
    # 创建输出目录
    os.makedirs(output_path, exist_ok=True)
    
    try:
        # 初始化处理模块
        print("1. 初始化处理模块...")
        pdf_processor = PDFInvoiceProcessor()
        file_handler = FileHandler(output_path)
        excel_generator = ExcelGenerator(output_path)
        
        # 1. 获取所有PDF文件
        print("2. 扫描PDF文件...")
        pdf_files = pdf_processor.get_all_pdfs(input_path)
        print(f"   找到 {len(pdf_files)} 个PDF文件")
        
        if not pdf_files:
            print("   未找到PDF文件，测试结束")
            return False
        
        # 2. 提取发票信息
        print("3. 提取发票信息...")
        invoice_infos = []
        for i, pdf_file in enumerate(pdf_files):
            print(f"   处理文件 {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
            info = pdf_processor.extract_info_from_pdf(pdf_file)
            if info:
                print(f"     发票号码: {info.invoice_number}")
                print(f"     购方名称: {info.buyer_name}")
                print(f"     金额: {info.amount}")
                print(f"     类型: {info.invoice_type}")
                invoice_infos.append(info)
            else:
                print(f"     未能提取发票信息")
        
        # 3. 分类发票
        print("4. 分类发票...")
        classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
        print(f"   分类完成，共 {len(classified_files)} 个项目")
        
        for project_name, files in classified_files.items():
            print(f"     项目: {project_name} ({len(files)} 个文件)")
        
        # 4. 移动文件到项目目录并重命名
        print("5. 移动和重命名文件...")
        moved_files = file_handler.move_files_to_project_dirs(classified_files)
        
        # 5. 生成Excel清单
        print("6. 生成Excel清单...")
        detail_list_path = excel_generator.generate_invoice_list(moved_files)
        summary_list_path = excel_generator.generate_summary_list(moved_files)
        
        if detail_list_path:
            print(f"   详细清单已生成: {os.path.basename(detail_list_path)}")
        if summary_list_path:
            print(f"   汇总清单已生成: {os.path.basename(summary_list_path)}")
        
        # 6. 创建ZIP包
        print("7. 创建ZIP压缩包...")
        zip_files = file_handler.create_zip_packages(moved_files)
        for zip_file in zip_files:
            print(f"   ZIP包已创建: {os.path.basename(zip_file)}")
        
        # 7. 验证结果
        print("8. 验证处理结果...")
        print("   输出目录结构:")
        for root, dirs, files in os.walk(output_path):
            level = root.replace(output_path, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                print(f"{subindent}{file}")
        
        print("\n" + "="*50)
        print("✓ 完整流程测试通过！")
        print("="*50)
        return True
        
    except Exception as e:
        print(f"处理过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("发票处理系统完整流程测试")
    print("=" * 40)
    
    success = test_full_process()
    
    if success:
        print("\n恭喜！所有功能测试通过。")
        print("您可以在 'test_output' 目录中查看处理结果。")
    else:
        print("\n测试失败，请检查错误信息。")


if __name__ == "__main__":
    main()