#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的冲红发票处理流程测试脚本
测试从识别到整理的完整冲红发票处理流程
"""

import os
import sys
import tempfile
import shutil

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler


def create_test_files_and_invoices():
    """创建测试文件和发票数据"""
    # 创建临时目录用于测试
    test_dir = tempfile.mkdtemp(prefix="red_invoice_test_")
    print(f"创建测试目录: {test_dir}")
    
    # 创建测试PDF文件（模拟真实的PDF文件）
    test_files = []
    for i in range(4):
        file_path = os.path.join(test_dir, f"test_invoice_{i+1}.pdf")
        # 创建一个简单的文本文件模拟PDF
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"测试发票文件 {i+1}")
        test_files.append(file_path)
    
    # 创建对应的发票信息
    invoices = []
    
    # 发票1: 正数发票
    invoice1 = InvoiceInfo()
    invoice1.invoice_number = "NOR2023001"
    invoice1.buyer_name = "测试公司A"
    invoice1.amount = "1000.00"
    invoice1.invoice_type = "普票"
    invoice1.invoice_date = "2023年08月10日"
    invoice1.is_red_invoice = False
    invoices.append(invoice1)
    
    # 发票2: 对应的冲红发票
    invoice2 = InvoiceInfo()
    invoice2.invoice_number = "RED2023001"
    invoice2.buyer_name = "测试公司A"
    invoice2.amount = "-1000.00"
    invoice2.invoice_type = "普票"
    invoice2.invoice_date = "2023年08月15日"
    invoice2.is_red_invoice = True
    invoices.append(invoice2)
    
    # 发票3: 另一张正数发票
    invoice3 = InvoiceInfo()
    invoice3.invoice_number = "NOR2023002"
    invoice3.buyer_name = "测试公司B"
    invoice3.amount = "2000.00"
    invoice3.invoice_type = "专票"
    invoice3.invoice_date = "2023年08月12日"
    invoice3.is_red_invoice = False
    invoices.append(invoice3)
    
    # 发票4: 没有对应正数发票的冲红发票
    invoice4 = InvoiceInfo()
    invoice4.invoice_number = "RED2023002"
    invoice4.buyer_name = "测试公司C"
    invoice4.amount = "-1500.00"
    invoice4.invoice_type = "普票"
    invoice4.invoice_date = "2023年08月20日"
    invoice4.is_red_invoice = True
    invoices.append(invoice4)
    
    return test_dir, test_files, invoices


def test_complete_red_invoice_process():
    """测试完整的冲红发票处理流程"""
    print("测试完整的冲红发票处理流程...")
    
    # 创建测试数据
    test_dir, test_files, invoices = create_test_files_and_invoices()
    
    try:
        # 创建输出目录
        output_dir = os.path.join(test_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        
        # 初始化文件处理器
        file_handler = FileHandler(output_dir)
        
        # 测试冲红发票处理
        red_invoices, positive_invoices_matched, positive_invoices_remaining = file_handler.handle_red_invoices(test_files, invoices)
        
        print(f"处理结果:")
        print(f"  - 冲红发票数量: {len(red_invoices)}")
        print(f"  - 匹配到被冲红发票数量: {len(positive_invoices_matched)}")
        print(f"  - 未匹配的正数发票数量: {len(positive_invoices_remaining)}")
        
        # 验证结果
        assert len(red_invoices) == 2, f"期望2个冲红发票，实际{len(red_invoices)}"
        assert len(positive_invoices_matched) == 1, f"期望1个匹配的被冲红发票，实际{len(positive_invoices_matched)}"
        assert len(positive_invoices_remaining) == 1, f"期望1个未匹配的正数发票，实际{len(positive_invoices_remaining)}"
        
        # 测试移动冲红发票到目录
        red_invoice_dir = file_handler.move_red_invoices_to_dir(red_invoices, positive_invoices_matched, output_dir)
        
        print(f"冲红发票已移动到: {red_invoice_dir}")
        
        # 验证目录结构
        assert os.path.exists(red_invoice_dir), "冲红发票目录未创建"
        assert os.path.exists(os.path.join(red_invoice_dir, "被冲红发票")), "被冲红发票子目录未创建"
        
        # 验证文件是否正确移动
        red_invoice_files = [f for f in os.listdir(red_invoice_dir) if f.endswith('.pdf')]
        red_positive_files = [f for f in os.listdir(os.path.join(red_invoice_dir, "被冲红发票")) if f.endswith('.pdf')]
        
        print(f"冲红发票目录中的文件: {red_invoice_files}")
        print(f"被冲红发票目录中的文件: {red_positive_files}")
        
        # 应该有1个冲红发票文件在主目录（未匹配的）
        # 应该有1个被冲红发票文件在子目录
        assert len(red_invoice_files) >= 1, "冲红发票目录中文件数量不正确"
        assert len(red_positive_files) == 1, "被冲红发票目录中文件数量不正确"
        
        print("\n✓ 完整冲红发票处理流程测试通过")
        return True
        
    except Exception as e:
        print(f"\n✗ 完整冲红发票处理流程测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 清理测试目录
        try:
            shutil.rmtree(test_dir)
            print(f"清理测试目录: {test_dir}")
        except Exception as e:
            print(f"清理测试目录失败: {e}")


def main():
    """主函数"""
    print("完整冲红发票处理流程测试")
    print("=" * 40)
    
    # 测试完整流程
    success = test_complete_red_invoice_process()
    
    if success:
        print("\n所有测试通过！")
    else:
        print("\n测试失败，请检查处理流程。")


if __name__ == "__main__":
    main()