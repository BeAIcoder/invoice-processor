#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终集成测试：验证金湾和示例北路的完整处理流程
"""

import os
import sys
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler
from excel_generator import ExcelGenerator
from pathlib import Path

def create_mock_pdf_files():
    """创建模拟的PDF文件内容"""
    # 创建测试目录
    test_dir = "integration_test_input"
    os.makedirs(test_dir, exist_ok=True)
    
    # 创建金湾发票内容
    rongcheng_content = """
    增值税电子普通发票
    发票代码：01234567890123456789
    发票号码：239898
    校验码：98765432109876543210
    购方信息：
    名称：甲某
    销方信息：
    名称：示例商业管理有限公司
    金额：30000.00
    价税合计：30000.00
    发票类型：增值税电子普通发票
    备注：不动产地址:云南省昆明市西山区金湾;铺位:DZ-M15;品牌:烤里脊肉;
    开票人：王五
    """
    
    # 创建示例北路发票内容
    changyuan_content = """
    增值税电子普通发票
    发票代码：98765432109876543210
    发票号码：239896
    校验码：12345678901234567890
    购方信息：
    名称：丁某
    销方信息：
    名称：示例商业管理有限公司
    金额：25000.00
    价税合计：25000.00
    发票类型：增值税电子普通发票
    备注：不动产地址:云南省昆明市五华区示例北路600号;铺位:A3201001;品牌:普洱茶专卖店
    开票人：王五
    """
    
    # 将内容保存到文件（模拟PDF文本提取结果）
    rongcheng_file = os.path.join(test_dir, "rongcheng_invoice.txt")
    changyuan_file = os.path.join(test_dir, "changyuan_invoice.txt")
    
    with Path(rongcheng_file).open("w", encoding="utf-8") as f:
        f.write(rongcheng_content)
    
    with Path(changyuan_file).open("w", encoding="utf-8") as f:
        f.write(changyuan_content)
    
    return test_dir

def test_integration_process():
    """测试完整的集成处理流程"""
    print("开始集成测试：金湾和示例北路发票处理")
    print("=" * 60)
    
    # 创建模拟输入
    input_dir = create_mock_pdf_files()
    output_dir = "integration_test_output"
    
    # 清理输出目录
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 初始化处理模块
    pdf_processor = PDFInvoiceProcessor()
    file_handler = FileHandler(output_dir)
    excel_generator = ExcelGenerator(output_dir)
    
    # 1. 获取所有"PDF文件"（实际上是文本文件）
    print("1. 扫描文件...")
    pdf_files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.txt')]
    print(f"   找到 {len(pdf_files)} 个文件")
    
    # 2. 提取发票信息
    print("\n2. 提取发票信息...")
    invoice_infos = []
    for pdf_file in pdf_files:
        print(f"   处理文件: {os.path.basename(pdf_file)}")
        # 读取文本内容
        with open(pdf_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # 使用PDF处理器解析文本
        info = pdf_processor._parse_invoice_info(text)
        invoice_infos.append(info)
        
        print(f"     发票号码: {info.invoice_number}")
        print(f"     购方名称: {info.buyer_name}")
        print(f"     金额: {info.amount}")
        print(f"     项目名称: {info.remarks}")
    
    # 3. 分类发票
    print("\n3. 分类发票...")
    classified_files = {}
    for pdf_file, info in zip(pdf_files, invoice_infos):
        project_name = info.remarks if info.remarks else "未知项目"
        if project_name not in classified_files:
            classified_files[project_name] = []
        classified_files[project_name].append({
            'file_path': pdf_file,
            'invoice_info': info
        })
    
    print(f"   分类完成，共 {len(classified_files)} 个项目:")
    for project_name, files in classified_files.items():
        print(f"     项目: {project_name} ({len(files)} 个文件)")
    
    # 4. 移动文件到项目目录并重命名
    print("\n4. 移动和重命名文件...")
    moved_files = file_handler.move_files_to_project_dirs(classified_files)
    
    # 显示移动结果
    for project_name, files in moved_files.items():
        print(f"   项目: {project_name}")
        for file_info in files:
            info = file_info['invoice_info']
            file_path = file_info['file_path']
            print(f"     - {os.path.basename(file_path)}")
    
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
        print(f"   ZIP包已创建: {zip_file}")
    
    print("\n" + "=" * 60)
    print("集成测试完成！")
    print(f"处理了 {len(pdf_files)} 个文件")
    print(f"创建了 {len(classified_files)} 个项目分类")
    print(f"生成了 {len(zip_files)} 个ZIP包")

def main():
    """主函数"""
    test_integration_process()

if __name__ == "__main__":
    main()
