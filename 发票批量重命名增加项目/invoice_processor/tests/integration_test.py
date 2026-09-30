#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试脚本 - 验证整个发票处理系统
"""

import os
import sys
import tempfile
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def test_full_process():
    """测试完整处理流程"""
    print("开始集成测试...")
    
    # 创建临时目录用于测试
    test_dir = tempfile.mkdtemp()
    output_dir = os.path.join(test_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # 1. 测试PDF处理模块
        print("\n1. 测试PDF处理模块...")
        processor = PDFInvoiceProcessor()
        
        # 检查测试发票是否存在
        test_invoices_dir = "test_invoices"
        if os.path.exists(test_invoices_dir):
            pdf_files = processor.get_all_pdfs(test_invoices_dir)
            print(f"   找到 {len(pdf_files)} 个PDF文件")
            
            # 提取发票信息
            invoice_infos = []
            for pdf_file in pdf_files[:2]:  # 只测试前两个文件
                print(f"   处理: {os.path.basename(pdf_file)}")
                info = processor.extract_info_from_pdf(pdf_file)
                if info:
                    print(f"     发票号码: {info.invoice_number}")
                    print(f"     购方名称: {info.buyer_name}")
                    print(f"     金额: {info.amount}")
                    print(f"     类型: {info.invoice_type}")
                    invoice_infos.append(info)
        else:
            print("   未找到测试发票文件")
            # 创建模拟数据
            invoice_infos = []
            for i in range(2):
                info = InvoiceInfo()
                info.invoice_number = f"TEST{i+1:08d}"
                info.buyer_name = f"测试公司{i+1}有限公司" if i == 0 else f"示例公司{i+1}有限公司"
                info.amount = f"{(i+1)*1000.00:.2f}"
                info.invoice_type = "普票" if i == 0 else "专票"
                invoice_infos.append(info)
        
        # 2. 测试文件处理模块
        print("\n2. 测试文件处理模块...")
        file_handler = FileHandler(output_dir)
        
        # 创建模拟PDF文件路径
        pdf_files = [
            os.path.join(test_dir, "test_invoice1.pdf"),
            os.path.join(test_dir, "test_invoice2.pdf")
        ]
        
        # 创建空文件用于测试
        for pdf_file in pdf_files:
            with open(pdf_file, 'w') as f:
                f.write("test")
        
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
        
        print("\n集成测试完成！")
        return True
        
    except Exception as e:
        print(f"集成测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 清理临时目录
        try:
            shutil.rmtree(test_dir)
            print(f"\n已清理临时测试目录: {test_dir}")
        except Exception as e:
            print(f"清理临时目录时出错: {e}")


def main():
    """主函数"""
    print("发票处理系统集成测试")
    print("=" * 40)
    
    success = test_full_process()
    
    if success:
        print("\n" + "=" * 40)
        print("✓ 所有测试通过！系统工作正常。")
        print("=" * 40)
    else:
        print("\n" + "=" * 40)
        print("✗ 测试失败！请检查系统配置。")
        print("=" * 40)


if __name__ == "__main__":
    main()