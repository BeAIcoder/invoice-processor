#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终集成测试 - 真实发票处理
"""

import os
import sys
import tempfile
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def final_integration_test():
    """最终集成测试"""
    print("最终集成测试 - 真实发票处理...")
    
    # 创建临时输出目录
    output_dir = "final_test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # 1. 测试PDF处理模块
        print("\n1. 测试PDF处理模块...")
        processor = PDFInvoiceProcessor()
        
        # 获取真实发票文件
        test_dir = "test_invoices"
        if not os.path.exists(test_dir):
            print(f"错误: 测试目录 {test_dir} 不存在")
            return False
        
        # 获取前3个PDF文件进行测试
        pdf_files = [os.path.join(test_dir, f) for f in os.listdir(test_dir) if f.endswith(".pdf")][:3]
        print(f"   找到 {len(pdf_files)} 个PDF文件")
        
        # 提取发票信息
        invoice_infos = []
        for pdf_file in pdf_files:
            print(f"   处理: {os.path.basename(pdf_file)}")
            info = processor.extract_info_from_pdf(pdf_file)
            if info:
                print(f"     发票号码: {info.invoice_number}")
                print(f"     购方名称: {info.buyer_name}")
                print(f"     金额: {info.amount}")
                print(f"     类型: {info.invoice_type}")
                invoice_infos.append(info)
        
        # 2. 测试文件处理模块
        print("\n2. 测试文件处理模块...")
        file_handler = FileHandler(output_dir)
        
        # 分类发票
        classified = file_handler.classify_invoices(pdf_files, invoice_infos)
        print(f"   分类完成，共 {len(classified)} 个项目")
        for project, files in classified.items():
            print(f"     项目: {project} ({len(files)} 个文件)")
        
        # 移动和重命名文件
        moved_files = file_handler.move_files_to_project_dirs(classified)
        print(f"   文件移动完成")
        for project, files in moved_files.items():
            print(f"     项目: {project} ({len(files)} 个文件已移动)")
            # 显示重命名后的文件名
            for file_path in files:
                if isinstance(file_path, dict):
                    actual_path = list(file_path.values())[0] if file_path else ""
                else:
                    actual_path = file_path
                file_name = os.path.basename(actual_path)
                print(f"       文件: {file_name}")
        
        # 创建ZIP包
        zip_files = file_handler.create_zip_packages(moved_files)
        print(f"   ZIP包创建完成，共 {len(zip_files)} 个文件")
        for zip_file in zip_files:
            print(f"     ZIP: {os.path.basename(zip_file)}")
        
        # 3. 测试Excel生成模块
        print("\n3. 测试Excel生成模块...")
        excel_generator = ExcelGenerator(output_dir)
        
        # 生成详细清单
        detail_list_path = excel_generator.generate_invoice_list(moved_files)
        if detail_list_path and os.path.exists(detail_list_path):
            print(f"   详细清单生成成功: {os.path.basename(detail_list_path)}")
        else:
            print("   详细清单生成失败")
        
        # 生成汇总清单
        summary_list_path = excel_generator.generate_summary_list(moved_files)
        if summary_list_path and os.path.exists(summary_list_path):
            print(f"   汇总清单生成成功: {os.path.basename(summary_list_path)}")
        else:
            print("   汇总清单生成失败")
        
        # 4. 验证输出结果
        print("\n4. 验证输出结果...")
        output_files = os.listdir(output_dir)
        print(f"   输出目录包含 {len(output_files)} 个文件/文件夹:")
        for item in output_files:
            item_path = os.path.join(output_dir, item)
            if os.path.isdir(item_path):
                subdir_files = os.listdir(item_path)
                print(f"     文件夹: {item} ({len(subdir_files)} 个文件)")
            else:
                print(f"     文件: {item}")
        
        # 验证关键功能
        success = True
        # 检查是否有项目目录
        project_dirs = [f for f in output_files if os.path.isdir(os.path.join(output_dir, f))]
        if len(project_dirs) == 0:
            print("   ✗ 未创建项目目录")
            success = False
        else:
            print(f"   ✓ 创建了 {len(project_dirs)} 个项目目录")
        
        # 检查ZIP文件
        zip_files_created = [f for f in output_files if f.endswith(".zip")]
        if len(zip_files_created) == 0:
            print("   ✗ 未创建ZIP文件")
            success = False
        else:
            print(f"   ✓ 创建了 {len(zip_files_created)} 个ZIP文件")
        
        # 检查Excel文件
        excel_files = [f for f in output_files if f.endswith(".xlsx")]
        if len(excel_files) < 2:
            print("   ✗ 未生成足够的Excel文件")
            success = False
        else:
            print(f"   ✓ 生成了 {len(excel_files)} 个Excel文件")
        
        print("\n" + "="*60)
        if success:
            print("🎉 最终集成测试通过！系统功能完整可用。")
        else:
            print("❌ 最终集成测试失败！系统存在问题。")
        print("="*60)
        
        return success
        
    except Exception as e:
        print(f"集成测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 不清理输出目录，让用户可以查看结果
        pass


def main():
    """主函数"""
    print("发票处理系统最终集成测试")
    print("=" * 40)
    
    success = final_integration_test()
    
    if success:
        print("\n" + "=" * 40)
        print("✅ 所有测试通过！系统已准备就绪。")
        print("您可以在 'final_test_output' 目录中查看处理结果。")
        print("=" * 40)
    else:
        print("\n" + "=" * 40)
        print("❌ 测试失败！请检查系统配置。")
        print("=" * 40)


if __name__ == "__main__":
    main()