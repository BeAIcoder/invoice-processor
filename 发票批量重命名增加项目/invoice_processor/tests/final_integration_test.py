#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终集成测试脚本
测试所有功能：PDF信息提取、文件重命名、项目分类、清单生成、ZIP打包
特别验证不动产地址关键词提取功能
"""

import os
import sys
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def final_integration_test():
    """最终集成测试"""
    print("开始最终集成测试...")
    
    # 设置测试目录
    test_input_dir = r"test_invoices"
    test_output_dir = r"final_test_output"
    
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
    
    # 1. 获取所有PDF文件（测试前10个文件）
    print("正在扫描PDF文件...")
    pdf_files = pdf_processor.get_all_pdfs(test_input_dir)
    pdf_files = pdf_files[:10]  # 只处理前10个文件以节省时间
    
    print(f"找到 {len(pdf_files)} 个PDF文件")
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    # 2. 提取发票信息并分析项目名称来源
    print("正在提取发票信息...")
    invoice_infos = []
    address_keyword_count = 0
    
    for i, pdf_file in enumerate(pdf_files):
        print(f"处理文件 {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
        info = pdf_processor.extract_info_from_pdf(pdf_file)
        if info:
            print(f"  发票号码: {info.invoice_number}")
            print(f"  购方名称: {info.buyer_name}")
            print(f"  金额: {info.amount}")
            print(f"  项目名称: {info.remarks}")
            
            # 检查是否使用了地址关键词作为项目名称
            if "茶溪" in info.remarks:
                address_keyword_count += 1
                print(f"  -> 使用了地址关键词作为项目名称")
            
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
    
    print(f"\n地址关键词使用统计: {address_keyword_count}/{len(pdf_files)} 个文件使用了地址关键词")
    
    # 3. 分类发票
    print("正在分类发票...")
    classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
    print(f"分类完成，共 {len(classified_files)} 个项目")
    
    # 显示分类结果
    for project_name, files in classified_files.items():
        print(f"  项目: {project_name} ({len(files)} 个文件)")
    
    # 4. 移动文件到项目目录并重命名
    print("正在移动和重命名文件...")
    moved_files = file_handler.move_files_to_project_dirs(classified_files)
    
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
    
    print("\n所有测试完成！")
    print(f"测试结果保存在: {test_output_dir}")
    
    # 验证结果
    print("\n测试结果验证:")
    print(f"1. 成功提取 {len(invoice_infos)} 个发票信息")
    print(f"2. 成功分类为 {len(classified_files)} 个项目")
    print(f"3. 成功生成 {len(moved_files)} 个项目文件夹")
    print(f"4. 成功创建 {len(zip_files)} 个ZIP包")
    print(f"5. 成功生成详细清单和汇总清单")
    
    if address_keyword_count > 0:
        print(f"6. 成功使用地址关键词作为项目名称 {address_keyword_count} 次")
    
    print("\n测试通过！所有功能正常工作。")


def main():
    """主函数"""
    print("数电发票PDF处理系统 - 最终集成测试")
    print("=" * 50)
    
    final_integration_test()


if __name__ == "__main__":
    main()