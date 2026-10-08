#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单元测试脚本
"""

import os
import sys
import unittest
import tempfile
import shutil

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor, InvoiceInfo
from file_handler import FileHandler
from excel_generator import ExcelGenerator
from pathlib import Path


class TestInvoiceProcessor(unittest.TestCase):
    """发票处理模块测试"""
    
    def setUp(self):
        """测试前准备"""
        self.test_dir = tempfile.mkdtemp()
        self.processor = PDFInvoiceProcessor()
        
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.test_dir)
        
    def test_invoice_info_creation(self):
        """测试发票信息对象创建"""
        info = InvoiceInfo()
        self.assertIsInstance(info, InvoiceInfo)
        self.assertEqual(info.invoice_number, "")
        self.assertEqual(info.check_code, "")
        self.assertEqual(info.buyer_name, "")
        self.assertEqual(info.amount, "")
        self.assertEqual(info.invoice_type, "")
        self.assertEqual(info.remarks, "")
        
    def test_get_all_pdfs(self):
        """测试获取PDF文件列表"""
        # 创建测试文件
        test_files = ["test1.pdf", "test2.pdf", "test.txt", "test3.pdf"]
        for filename in test_files:
            filepath = os.path.join(self.test_dir, filename)
            with Path(filepath).open("w") as f:
                f.write("test")
        
        # 测试获取PDF文件
        pdf_files = self.processor.get_all_pdfs(self.test_dir)
        self.assertEqual(len(pdf_files), 3)
        
        # 测试单个文件
        single_pdf = os.path.join(self.test_dir, "single.pdf")
        with Path(single_pdf).open("w") as f:
            f.write("test")
        single_result = self.processor.get_all_pdfs(single_pdf)
        self.assertEqual(len(single_result), 1)


class TestFileHandler(unittest.TestCase):
    """文件处理模块测试"""
    
    def setUp(self):
        """测试前准备"""
        self.test_dir = tempfile.mkdtemp()
        self.handler = FileHandler(self.test_dir)
        
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.test_dir)
        
    def test_sanitize_filename(self):
        """测试文件名清理"""
        test_cases = [
            ("test/file:name*.pdf", "test_file_name_.pdf"),
            ("normal_filename.pdf", "normal_filename.pdf"),
            ("", "unnamed"),
            ("   ...   ", "unnamed")
        ]
        
        for input_name, expected in test_cases:
            with self.subTest(input_name=input_name):
                result = self.handler._sanitize_filename(input_name)
                self.assertEqual(result, expected)
                
    def test_classify_invoices(self):
        """测试发票分类"""
        # 创建测试数据
        pdf_files = ["file1.pdf", "file2.pdf", "file3.pdf"]
        invoice_infos = []
        
        # 创建发票信息
        info1 = InvoiceInfo()
        info1.buyer_name = "公司A"
        invoice_infos.append(info1)
        
        info2 = InvoiceInfo()
        info2.buyer_name = "公司B"
        invoice_infos.append(info2)
        
        info3 = InvoiceInfo()
        info3.buyer_name = "公司A"
        invoice_infos.append(info3)
        
        # 测试分类
        classified = self.handler.classify_invoices(pdf_files, invoice_infos)
        self.assertEqual(len(classified), 2)
        self.assertIn("公司A", classified)
        self.assertIn("公司B", classified)
        self.assertEqual(len(classified["公司A"]), 2)
        self.assertEqual(len(classified["公司B"]), 1)


class TestExcelGenerator(unittest.TestCase):
    """Excel生成模块测试"""
    
    def setUp(self):
        """测试前准备"""
        self.test_dir = tempfile.mkdtemp()
        self.generator = ExcelGenerator(self.test_dir)
        
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.test_dir)
        
    def test_generate_summary_list(self):
        """测试生成汇总清单"""
        # 创建测试数据
        test_data = {
            "测试项目": [
                {
                    'file_path': 'test1.pdf',
                    'invoice_info': InvoiceInfo()
                }
            ]
        }
        
        test_data["测试项目"][0]['invoice_info'].invoice_number = "12345678"
        test_data["测试项目"][0]['invoice_info'].buyer_name = "测试公司"
        test_data["测试项目"][0]['invoice_info'].amount = "1000.00"
        test_data["测试项目"][0]['invoice_info'].invoice_type = "专票"
        
        # 生成汇总清单
        excel_path = self.generator.generate_summary_list(test_data)
        self.assertTrue(os.path.exists(excel_path))
        self.assertTrue(excel_path.endswith("发票汇总清单.xlsx"))


def main():
    """主测试函数"""
    print("开始运行单元测试...")
    
    # 运行测试
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()
