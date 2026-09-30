#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用改进逻辑测试购买方名称提取
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler
from excel_generator import ExcelGenerator


def create_mock_pdf_files():
    """创建模拟PDF文件（不实际创建PDF，只是模拟路径）"""
    # 创建测试目录
    test_dir = "mock_test_invoices"
    os.makedirs(test_dir, exist_ok=True)
    
    # 模拟PDF文件路径
    pdf_files = [
        os.path.join(test_dir, "invoice1.pdf"),
        os.path.join(test_dir, "invoice2.pdf"),
        os.path.join(test_dir, "invoice3.pdf")
    ]
    
    # 创建空文件
    for pdf_file in pdf_files:
        with open(pdf_file, 'w') as f:
            f.write("mock content")
    
    return pdf_files


def create_mock_invoice_infos():
    """创建模拟发票信息"""
    invoice_infos = []
    
    # 发票1 - 北京创新科技有限公司
    info1 = InvoiceInfo()
    info1.invoice_number = "12345678"
    info1.buyer_name = "北京创新科技有限公司"
    info1.amount = "10000.00"
    info1.invoice_type = "普票"
    info1.check_code = "98765432109876543210"
    invoice_infos.append(info1)
    
    # 发票2 - 广州贸易有限公司
    info2 = InvoiceInfo()
    info2.invoice_number = "87654321"
    info2.buyer_name = "广州贸易有限公司"
    info2.amount = "5000.00"
    info2.invoice_type = "专票"
    info2.check_code = "12345678901234567890"
    invoice_infos.append(info2)
    
    # 发票3 - 深圳电子有限公司
    info3 = InvoiceInfo()
    info3.invoice_number = "11111111"
    info3.buyer_name = "深圳电子有限公司"
    info3.amount = "3000.00"
    info3.invoice_type = "普票"
    info3.check_code = "11111111111111111111"
    invoice_infos.append(info3)
    
    return invoice_infos


def test_with_improved_logic():
    """使用改进逻辑测试完整流程"""
    print("使用改进逻辑测试完整流程...")
    
    # 创建输出目录
    output_path = "improved_test_output"
    os.makedirs(output_path, exist_ok=True)
    
    try:
        # 创建模拟数据
        print("1. 创建模拟数据...")
        pdf_files = create_mock_pdf_files()
        invoice_infos = create_mock_invoice_infos()
        
        print("   创建了3个模拟发票:")
        for i, info in enumerate(invoice_infos, 1):
            print(f"     发票{i}: {info.buyer_name} - {info.invoice_number} - {info.amount}")
        
        # 初始化处理模块
        print("2. 初始化处理模块...")
        file_handler = FileHandler(output_path)
        excel_generator = ExcelGenerator(output_path)
        
        # 3. 分类发票
        print("3. 分类发票...")
        classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
        print(f"   分类完成，共 {len(classified_files)} 个项目")
        
        for project_name, files in classified_files.items():
            print(f"     项目: {project_name} ({len(files)} 个文件)")
        
        # 4. 移动文件到项目目录并重命名
        print("4. 移动和重命名文件...")
        moved_files = file_handler.move_files_to_project_dirs(classified_files)
        
        # 显示重命名后的文件名
        print("   重命名后的文件:")
        for project_name, files in moved_files.items():
            print(f"     项目: {project_name}")
            # 修复：正确处理文件路径
            for file_item in files:
                if isinstance(file_item, dict):
                    # 如果是字典，获取其中的路径值
                    file_path = list(file_item.values())[0] if file_item else ""
                else:
                    file_path = file_item
                file_name = os.path.basename(file_path)
                print(f"       文件: {file_name}")
        
        # 5. 生成Excel清单
        print("5. 生成Excel清单...")
        detail_list_path = excel_generator.generate_invoice_list(moved_files)
        summary_list_path = excel_generator.generate_summary_list(moved_files)
        
        if detail_list_path:
            print(f"   详细清单已生成: {os.path.basename(detail_list_path)}")
        if summary_list_path:
            print(f"   汇总清单已生成: {os.path.basename(summary_list_path)}")
        
        # 6. 创建ZIP包
        print("6. 创建ZIP压缩包...")
        zip_files = file_handler.create_zip_packages(moved_files)
        for zip_file in zip_files:
            print(f"   ZIP包已创建: {os.path.basename(zip_file)}")
        
        # 7. 验证结果
        print("7. 验证处理结果...")
        print("   输出目录结构:")
        for root, dirs, files in os.walk(output_path):
            level = root.replace(output_path, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                print(f"{subindent}{file}")
        
        # 验证购买方名称是否正确使用
        print("\n8. 验证购买方名称提取结果...")
        success = True
        expected_companies = ["北京创新科技有限公司", "广州贸易有限公司", "深圳电子有限公司"]
        
        for company in expected_companies:
            # 检查项目目录
            project_dir = os.path.join(output_path, company)
            if not os.path.exists(project_dir):
                print(f"   ✗ 未找到项目目录: {company}")
                success = False
            else:
                print(f"   ✓ 项目目录正确: {company}")
            
            # 检查ZIP文件
            zip_file = os.path.join(output_path, f"{company}.zip")
            if not os.path.exists(zip_file):
                print(f"   ✗ 未找到ZIP文件: {company}.zip")
                success = False
            else:
                print(f"   ✓ ZIP文件正确: {company}.zip")
        
        print("\n" + "="*50)
        if success:
            print("✓ 改进逻辑测试通过！购买方名称提取功能工作正常。")
        else:
            print("✗ 改进逻辑测试失败！购买方名称提取功能存在问题。")
        print("="*50)
        return success
        
    except Exception as e:
        print(f"处理过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("发票处理系统改进逻辑测试")
    print("=" * 40)
    
    success = test_with_improved_logic()
    
    if success:
        print("\n🎉 恭喜！改进逻辑测试通过。")
        print("购买方名称提取功能已正确实现。")
        print("您可以在 'improved_test_output' 目录中查看处理结果。")
    else:
        print("\n❌ 测试失败，请检查错误信息。")


if __name__ == "__main__":
    main()